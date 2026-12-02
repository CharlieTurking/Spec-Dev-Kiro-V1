import { execFileSync } from 'child_process';
import * as fs from 'fs';
import * as path from 'path';
import * as cdk from 'aws-cdk-lib';
import * as apigateway from 'aws-cdk-lib/aws-apigateway';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';

/** Python packages the Lambda needs at runtime (boto3 is provided by the runtime). */
const PYTHON_DEPENDENCIES = ['fastapi', 'mangum', 'jinja2', 'pydantic'];

/** The FastAPI package lives in <repo>/app; this file is <repo>/infra/lib. */
const APP_DIR = path.resolve(__dirname, '..', '..', 'app');

export interface ApiStackProps extends cdk.StackProps {
  readonly table: dynamodb.ITable;
}

/** Stateless resources: the FastAPI Lambda and the API Gateway in front of it. */
export class ApiStack extends cdk.Stack {
  public readonly api: apigateway.LambdaRestApi;

  constructor(scope: Construct, id: string, props: ApiStackProps) {
    super(scope, id, props);

    const logGroup = new logs.LogGroup(this, 'HandlerLogs', {
      retention: logs.RetentionDays.ONE_MONTH,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const handler = new lambda.Function(this, 'Handler', {
      runtime: lambda.Runtime.PYTHON_3_12,
      architecture: lambda.Architecture.X86_64,
      // Expects app/lambda_handler.py exposing `handler = Mangum(app)`.
      handler: 'app.lambda_handler.handler',
      code: lambda.Code.fromAsset(APP_DIR, {
        exclude: ['__pycache__', '*.pyc'],
        bundling: {
          // Docker fallback, used only when local bundling is unavailable.
          image: lambda.Runtime.PYTHON_3_12.bundlingImage,
          command: [
            'bash', '-c',
            `pip install ${PYTHON_DEPENDENCIES.join(' ')} -t /asset-output && ` +
            'mkdir -p /asset-output/app && cp -r /asset-input/. /asset-output/app',
          ],
          local: {
            tryBundle(outputDir: string): boolean {
              try {
                execFileSync('python3', [
                  '-m', 'pip', 'install', ...PYTHON_DEPENDENCIES,
                  '-t', outputDir,
                  '--platform', 'manylinux2014_x86_64',
                  '--implementation', 'cp',
                  '--python-version', '3.12',
                  '--only-binary=:all:',
                  '--upgrade',
                ], { stdio: 'inherit' });
                fs.cpSync(APP_DIR, path.join(outputDir, 'app'), {
                  recursive: true,
                  filter: (src) => !src.includes('__pycache__'),
                });
                return true;
              } catch {
                return false;
              }
            },
          },
        },
      }),
      memorySize: 512,
      timeout: cdk.Duration.seconds(10),
      logGroup,
      environment: {
        // Generated table name, passed by reference rather than hardcoded.
        TABLE_NAME: props.table.tableName,
      },
    });

    // Least-privilege read/write on this one table.
    props.table.grantReadWriteData(handler);

    // Proxy every path to FastAPI so /api/links, /stats, /health and /{short_code} all work.
    this.api = new apigateway.LambdaRestApi(this, 'Api', {
      handler,
      proxy: true,
      deployOptions: {
        throttlingRateLimit: 50,
        throttlingBurstLimit: 100,
      },
    });

    new cdk.CfnOutput(this, 'ApiUrl', { value: this.api.url });
  }
}
