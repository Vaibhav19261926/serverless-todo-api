# Serverless Todo API

A Todo CRUD REST API on AWS with Amazon Cognito authentication, defined as code using AWS SAM.

## Architecture

```mermaid
flowchart LR
    C[Postman / Client] -->|ID token| A[API Gateway]
    A -.->|validates token| U[Cognito User Pool]
    A --> L[AWS Lambda - Python]
    L --> D[(DynamoDB)]
```

## Tech Stack

API Gateway, AWS Lambda (Python 3.13), DynamoDB, Cognito, AWS SAM, Postman

## API Endpoints

All endpoints require the header `Authorization: <Cognito ID token>`.

| Method | Path | Description | Success |
|---|---|---|---|
| POST | `/todos` | Create a todo | 201 |
| GET | `/todos` | List all todos | 200 |
| PUT | `/todos/{id}` | Update a todo | 200 |
| DELETE | `/todos/{id}` | Delete a todo | 200 |

Request body for create and update:

```json
{ "title": "Buy milk", "done": false }
```

Requests without a valid token receive `401 Unauthorized`.

## Project Structure

```
.
├── src/app.py          # Lambda handler
├── template.yaml       # AWS SAM template
└── postman/            # Postman collection
```

## Getting Started

**Prerequisites:** AWS account, AWS CLI (configured), AWS SAM CLI, Python 3.13

```bash
sam build
sam deploy --guided
```

Note the `ApiUrl`, `UserPoolId` and `ClientId` outputs.

### Create a test user

Replace the values in angle brackets.

```bash
aws cognito-idp admin-create-user --user-pool-id <UserPoolId> --username <email> --message-action SUPPRESS
aws cognito-idp admin-set-user-password --user-pool-id <UserPoolId> --username <email> --password "<password>" --permanent
aws cognito-idp initiate-auth --auth-flow USER_PASSWORD_AUTH --client-id <ClientId> --auth-parameters "USERNAME=<email>,PASSWORD=<password>" --query "AuthenticationResult.IdToken" --output text
```

### Test with Postman

1. Import the collection from `postman/`.
2. Set the `baseUrl` and `token` collection variables.
3. Run **create**, then use the returned `id` in the **update** and **delete** URLs.

## Cleanup

```bash
sam delete
```

## Limitations and Future Improvements

- Todos are shared by all logged-in users. Next step: store them per user using the Cognito `sub` claim.
- Listing uses a DynamoDB scan, which suits only small datasets.
- Add unit tests and a CI/CD pipeline with GitHub Actions.
