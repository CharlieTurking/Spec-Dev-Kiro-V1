import * as cdk from 'aws-cdk-lib';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { Construct } from 'constructs';

/**
 * Stateful resources only. Kept in its own stack with termination protection
 * so that redeploying the API never touches the data.
 */
export class DatabaseStack extends cdk.Stack {
  /** Links table. Partition key is the short code, matching `links.short_code`. */
  public readonly table: dynamodb.Table;

  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, { ...props, terminationProtection: true });

    // No physical table name: CDK generates one and the API stack receives it by reference.
    this.table = new dynamodb.Table(this, 'LinksTable', {
      partitionKey: { name: 'short_code', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      deletionProtection: true,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });
  }
}
