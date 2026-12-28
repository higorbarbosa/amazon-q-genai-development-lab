const cdk = require('aws-cdk-lib');
const fs = require('fs');
const app = new cdk.App({analyticsReporting:false});
const stack = new cdk.Stack(app, 'SupportDesk', {synthesizer:new cdk.BootstraplessSynthesizer()});
const {aws_iam:iam, aws_lambda:lambda, aws_dynamodb:db, aws_logs:logs, aws_apigatewayv2:api} = cdk;
const name=cdk.Fn.sub('${AWS::StackName}-triage');
const group=new logs.CfnLogGroup(stack,'Logs',{logGroupName:'/aws/lambda/'+name,retentionInDays:1});
const table=new db.CfnTable(stack,'Cases',{billingMode:'PAY_PER_REQUEST',
  attributeDefinitions:[{attributeName:'requestId',attributeType:'S'}],
  keySchema:[{attributeName:'requestId',keyType:'HASH'}]});
const role=new iam.CfnRole(stack,'WorkerRole',{
  assumeRolePolicyDocument:{Version:'2012-10-17',Statement:[{Effect:'Allow',Principal:{Service:'lambda.amazonaws.com'},Action:'sts:AssumeRole'}]},
  policies:[{policyName:'Triage',policyDocument:{Version:'2012-10-17',Statement:[
    {Effect:'Allow',Action:'bedrock:InvokeModel',Resource:'arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0'},
    {Effect:'Allow',Action:'dynamodb:PutItem',Resource:table.attrArn},
    {Effect:'Allow',Action:['logs:CreateLogStream','logs:PutLogEvents'],Resource:group.attrArn}
  ]}}]});
const fn=new lambda.CfnFunction(stack,'Worker',{functionName:name,role:role.attrArn,runtime:'python3.12',
  handler:'index.handler',memorySize:256,timeout:24,environment:{variables:{TABLE:table.ref}},
  code:{zipFile:fs.readFileSync(__dirname+'/handler.py','utf8')}});
const gateway=new api.CfnApi(stack,'Api',{name,protocolType:'HTTP'});
const integration=new api.CfnIntegration(stack,'Integration',{apiId:gateway.ref,integrationType:'AWS_PROXY',
  integrationUri:fn.attrArn,payloadFormatVersion:'2.0'});
new api.CfnRoute(stack,'Route',{apiId:gateway.ref,routeKey:'POST /triage',
  authorizationType:'AWS_IAM',target:'integrations/'+integration.ref});
new api.CfnStage(stack,'Stage',{apiId:gateway.ref,stageName:'$default',autoDeploy:true,
  defaultRouteSettings:{throttlingRateLimit:2,throttlingBurstLimit:3}});
new lambda.CfnPermission(stack,'AllowAPI',{action:'lambda:InvokeFunction',functionName:fn.ref,
  principal:'apigateway.amazonaws.com',sourceArn:'arn:aws:execute-api:us-east-1:'+cdk.Aws.ACCOUNT_ID+':'+gateway.ref+'/*/POST/triage'});
for (const [k,value] of Object.entries({Endpoint:gateway.attrApiEndpoint,Table:table.ref,FunctionName:name,ApiId:gateway.ref}))
  new cdk.CfnOutput(stack,k,{value});
console.log(JSON.stringify(app.synth().getStackArtifact(stack.artifactId).template,null,2));
