#!/usr/bin/env node
import * as cdk from 'aws-cdk-lib';
import { ApiStack } from '../lib/api-stack';
import { DatabaseStack } from '../lib/database-stack';

const app = new cdk.App();

// Region and account come from the CLI profile; set `env` here to pin them.
const database = new DatabaseStack(app, 'UrlShortenerDatabase');
new ApiStack(app, 'UrlShortenerApi', { table: database.table });
