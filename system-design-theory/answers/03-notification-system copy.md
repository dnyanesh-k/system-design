# Design a Notification System

## 1. Understanding the Problem

### 1.1 What is a Notification System?

A Notification System is a centralized platform that allows different application services to send messages to users through multiple communication channels, such as:

- Push Notifications
- Email
- SMS

Instead of every application service implementing its own email, SMS, and push notification delivery logic, a centralized Notification Service handles the complete notification lifecycle.

It accepts notification requests from upstream services, determines the delivery channel, checks user preferences, schedules delivery, and forwards the message to the appropriate external provider.

**Example:**

Consider an e-commerce application.

When a user places an order, multiple events may occur:

- The Order Service needs to send an order confirmation.
- The Payment Service needs to send a payment receipt.
- The Shipping Service needs to send a delivery update.
- The Marketing Service may send promotional offers.

Rather than implementing email, SMS, and push integrations separately in each service, all these services communicate with a centralized Notification System.

The Notification System is responsible for reliably delivering these messages.

### 1.2 What are the main responsibilities?

The Notification System acts as an internal messaging platform used by other engineering teams.

Its main responsibilities include:

1. Accepting notification requests from upstream application services.
2. Supporting immediate and scheduled notifications.
3. Sending notifications to individual users.
4. Sending bulk campaigns to a segment of users.
5. Supporting multiple delivery channels.
6. Respecting user notification preferences.
7. Handling delivery failures through retries.
8. Preventing duplicate notifications.
9. Prioritizing critical notifications over promotional messages.

### 1.3 Understanding the different notification types

Before designing the architecture, we should understand the types of notifications the system needs to support.

**A. Transactional Notifications**

These notifications are triggered by important application events.

Examples:

- Order confirmation.
- Payment successful.
- Password reset OTP.
- Account security alert.
- Shipment dispatched.

These notifications are generally time-sensitive and may have high priority.

**B. Promotional Notifications**

These notifications are sent to encourage users to interact with a product or service.

Examples:

- Discount offers.
- Seasonal promotions.
- New product announcements.
- Marketing campaigns.

These notifications are usually sent to large groups of users and can tolerate some delivery delay.

**C. Scheduled Notifications**

These notifications are created in advance and delivered at a specified time.

Examples:

- Appointment reminders.
- Payment due reminders.
- Scheduled promotional campaigns.
- Event reminders.

### 1.4 Understanding the system's customers

This is primarily a platform-level system rather than a standalone user-facing application.

Its customers are other internal application services.

For example:

| Internal service | Notification requirement |
|---|---|
| Authentication Service | Send OTP through SMS or email |
| Order Service | Send order confirmation |
| Payment Service | Send payment receipt |
| Shipping Service | Send delivery updates |
| Marketing Service | Send bulk promotional campaigns |

The Notification System abstracts the underlying delivery infrastructure from these services.

An upstream service only needs to specify the recipient, notification content or template, delivery channel, and scheduling information.

---

## 2. Functional Requirements

Functional requirements describe what the system must do.

### 2.1 Core Functional Requirements

We should prioritize the following three requirements.

**Requirement 1: Send notifications to individual users**
**Requirement 2: Send campaigns to a segment of users**
**Requirement 3: Manage user notification preferences**

**Requirement 1: Send notifications to individual users**
Upstream services should be able to request notifications through push, email, or SMS.

The system must support both:

- Immediate delivery.
- Scheduled delivery at a future time.

Example:

The Order Service requests an email notification immediately after an order is successfully placed.

**Requirement 2: Send campaigns to a segment of users**

Upstream services should be able to send the same notification to a large group of users.

The system must support:

- Immediate campaigns.
- Scheduled campaigns.
- Audience segmentation.

Example:

The Marketing Service wants to send a discount notification to one million users who have opted into promotional communications.

The system should expand the campaign into individual delivery tasks and process them asynchronously.

**Requirement 3: Manage user notification preferences**

Users should be able to configure how they receive notifications.

The system must support:

- Channel-level opt-outs.
- Quiet hours.
- User-specific notification preferences.

Example:

A user may allow promotional emails but disable promotional SMS notifications.

Another user may allow all notification types but request that non-urgent notifications not be delivered between 10 PM and 8 AM.

### 2.2 Additional Requirements

These are useful supporting requirements that naturally follow from the core functionality.

- Track notification status.
- Support retry mechanisms.
- Support delivery prioritization.
- Prevent duplicate processing.
- Handle invalid or unavailable destinations.
- Support notification expiration.
- Provide delivery failure information to upstream services.

### 2.3 Out of Scope

To maintain a manageable interview scope, we can explicitly exclude:

- Template management and rich-content authoring.
- Delivery analytics dashboards, such as open rates and click-through rates.
- In-app notification feeds and badge counts.
- Advanced cross-campaign frequency capping.
- Marketing campaign creation interfaces.

We will assume that notification templates and campaign audiences are supplied by upstream services.

---

## 3. Non-Functional Requirements

Non-functional requirements describe the quality attributes and operational characteristics of the system.

For this problem, scalability, reliability, availability, and delivery latency are especially important.

### 3.1 Scalability

The system must support a large number of notification requests.

Let's establish a hypothetical workload.

**Assumptions:**

- Total notifications: 10 million per day.
- Average traffic: 10 million / 86,400 seconds.
- Peak traffic: 5,000 notifications per second.
- Campaign size: 1 million users.
- Campaign delivery target: 5 minutes.

Average throughput:
$$
\frac{10,000,000}{86,400} \approx 116
$$
So the average load is approximately 116 notifications per second.

However, average throughput does not represent the actual challenge.

Promotional campaigns can create sudden traffic spikes.

For example, if a marketing service sends a campaign to one million users and expects delivery within five minutes:

$$
\frac{1,000,000}{300}
\approx 3,333
$$

The system must process approximately 3,333 notifications per second for that campaign alone.

Therefore, we will design for approximately 5,000 notification delivery tasks per second as an initial peak-capacity assumption.

These numbers are design assumptions, not fixed requirements.

### 3.2 Reliability

The system must not lose notifications after acknowledging their acceptance.

For example:

If the Order Service submits an order confirmation and the Notification System returns HTTP 202 Accepted, the request must be durably recorded.

Even if a worker crashes immediately afterward, the notification must remain available for processing.

We should use durable message queues and persistent storage to achieve this.

### 3.3 Availability

The Notification System should remain available even when individual components fail.

For example:

- If an email provider becomes unavailable, push and SMS delivery should continue.
- If one worker crashes, another worker should process the pending task.
- If a consumer is temporarily unavailable, the message should remain in the queue.

We should avoid a single point of failure in the architecture.

### 3.4 Low Latency

Critical notifications should be processed quickly.

Examples:

- OTP notifications.
- Password reset notifications.
- Payment confirmation.
- Security alerts.

We should aim for an internal dispatch latency of less than five seconds for high-priority notifications under normal provider conditions.

The actual end-to-end delivery time also depends on external providers and mobile networks, so a strict five-second guarantee cannot be made unconditionally.

### 3.5 Durability

Once a notification is accepted, its request and processing state should survive application crashes and infrastructure failures.

We can achieve this using:

- Persistent notification records.
- Durable message queues.
- Database replication.
- Retry mechanisms.
- Dead-letter queues.

### 3.6 Consistency

The system must respect the latest applicable user preferences.

For example:

If a user has opted out of promotional SMS, the system should not send promotional SMS messages to that user.

Preference changes must be applied before dispatch, not merely when a campaign is initially created.

### 3.7 Security

The system should protect user contact information and notification content.

Important considerations:

- Authentication and authorization for upstream services.
- Encryption at rest and in transit.
- Secure storage of device tokens and contact information.
- Protection of OTPs and sensitive notification payloads.
- Audit logging for important notifications.

---

## 4. The Setup

Before designing the architecture, we should identify the core entities and the interfaces through which different services communicate.

## 4.1 Defining the Core Entities

The following entities represent the main objects in the system.

### A. User

Represents the recipient of a notification.

| Field | Description |
|---|---|
| user_id | Unique identifier of the user |
| email | User's email address |
| phone_number | User's phone number |
| created_at | Account creation timestamp |

A user can have multiple devices and multiple delivery channels.

### B. Notification

Represents a notification request submitted by an upstream service.

| Field | Description |
|---|---|
| notification_id | Unique notification identifier |
| user_id | Recipient identifier |
| notification_type | Transactional or promotional |
| channel | Email, SMS, or push |
| priority | High, normal, or low |
| payload | Notification content or template variables |
| scheduled_at | Scheduled delivery timestamp |
| status | Current notification status |
| created_at | Creation timestamp |

### C. Notification Preference

Stores the communication preferences configured by a user.

| Field | Description |
|---|---|
| user_id | User identifier |
| channel | Email, SMS, or push |
| notification_type | Transactional or promotional |
| enabled | Whether the user allows this category |
| quiet_hours_start | Quiet-hours start time |
| quiet_hours_end | Quiet-hours end time |
| timezone | User's timezone |

Example:

| Channel | Type | Enabled |
|---|---|---|
| Email | Promotional | Yes |
| SMS | Promotional | No |
| Push | Promotional | Yes |
| SMS | Transactional | Yes |

This means promotional SMS messages must not be delivered, but transactional SMS messages may be delivered.

Any legal, regulatory, or provider-specific restrictions must also be enforced.

### D. Campaign

Represents a bulk notification request.

| Field | Description |
|---|---|
| campaign_id | Unique campaign identifier |
| created_by | Upstream service |
| audience_definition | Target user segment |
| message_template | Campaign content or template |
| channel | Delivery channel |
| scheduled_at | Campaign execution time |
| status | Campaign status |
| created_at | Creation timestamp |

### E. Delivery Attempt

Represents an attempt to deliver a notification through an external provider.

| Field | Description |
|---|---|
| attempt_id | Unique attempt identifier |
| notification_id | Associated notification |
| provider | External delivery provider |
| attempt_number | Number of attempts |
| status | Success or failure |
| error_code | Provider error information |
| attempted_at | Attempt timestamp |

A notification can have multiple delivery attempts.

For example, if an email provider returns a temporary error, the system can retry the same notification later.

### F. Device Token

Stores device registration information for push notifications.

| Field | Description |
|---|---|
| device_id | Unique device identifier |
| user_id | Associated user |
| push_token | Device push token |
| platform | Android or iOS |
| updated_at | Last token update |

One user can register multiple devices.

---

## 4.2 API or System Interface

Now let's define how upstream services interact with the Notification System.

We will expose REST APIs for notification submission and preference management.

### API 1: Send a notification

**Endpoint**

`POST /v1/notifications`

**Request**

```json
{
  "user_id": "user_123",
  "notification_type": "transactional",
  "channel": "email",
  "priority": "high",
  "template_id": "order_confirmation",
  "payload": {
    "order_id": "ORD_987",
    "amount": 2500
  },
  "scheduled_at": null,
  "idempotency_key": "order_987_confirmation"
}
```

**Response**

```json
{
  "notification_id": "notif_1001",
  "status": "accepted",
  "message": "Notification accepted for processing"
}
```

We return HTTP 202 Accepted because the request has been durably accepted but has not necessarily been delivered.

The idempotency key allows an upstream service to safely retry a submission without creating another logical notification.

### API 2: Schedule a notification

**Endpoint**

`POST /v1/notifications`

**Request**

```json
{
  "user_id": "user_123",
  "notification_type": "transactional",
  "channel": "push",
  "priority": "normal",
  "template_id": "appointment_reminder",
  "payload": {
    "appointment_id": "APT_100",
    "appointment_time": "2026-12-25T10:00:00Z"
  },
  "scheduled_at": "2026-12-24T10:00:00Z",
  "idempotency_key": "appointment_100_reminder"
}
```

The system stores the notification and schedules it for future processing.

### API 3: Create a campaign

**Endpoint**

`POST /v1/campaigns`

**Request**

```json
{
  "campaign_name": "Year End Sale",
  "audience": {
    "segment": "active_users"
  },
  "channel": "push",
  "template_id": "year_end_sale",
  "priority": "low",
  "scheduled_at": "2026-12-24T09:00:00Z"
}
```

**Response**

```json
{
  "campaign_id": "campaign_501",
  "status": "scheduled"
}
```

The Campaign Service will expand the audience into individual notification delivery tasks.

### API 4: Update notification preferences

**Endpoint**

`PUT /v1/users/{user_id}/notification-preferences`

**Request**

```json
{
  "preferences": [
    {
      "channel": "email",
      "type": "promotional",
      "enabled": true
    },
    {
      "channel": "sms",
      "type": "promotional",
      "enabled": false
    },
    {
      "channel": "push",
      "type": "promotional",
      "enabled": true
    }
  ],
  "quiet_hours": {
    "start": "22:00",
    "end": "08:00",
    "timezone": "Asia/Kolkata"
  }
}
```

### API 5: Get notification status

**Endpoint**

`GET /v1/notifications/{notification_id}`

**Response**

```json
{
  "notification_id": "notif_1001",
  "status": "delivered",
  "channel": "email",
  "attempt_count": 1,
  "delivered_at": "2026-12-23T10:05:00Z"
}
```

The status should distinguish between accepted, queued, submitted to provider, and confirmed delivery where the provider supports delivery receipts.

---

# 5. High-Level Design

Now that we understand the requirements, entities, and APIs, we can design the complete system.

We will start with a simple architecture and progressively introduce components to satisfy each functional requirement.

## 5.1 Main Components

Our system will contain the following components:

1. API Gateway
2. Notification Service
3. Notification Database
4. User Preference Service
5. Scheduler Service
6. Campaign Service
7. Message Broker
8. Notification Workers
9. External Delivery Providers

### Architecture Diagram

```mermaid
flowchart TB
    A[Upstream Services]
    A1[Order Service]
    A2[Payment Service]
    A3[Marketing Service]

    A1 --> B
    A2 --> B
    A3 --> B

    B[API Gateway]
    B --> C[Notification Service]

    C --> D[(Notification DB)]
    C --> E[Message Broker]

    F[Scheduler Service] --> D
    F --> E

    G[Campaign Service] --> D
    G --> E

    H[Preference Service] --> I[(Preference DB)]

    E --> J[Notification Workers]

    J --> H
    J --> K[Provider Adapters]

    K --> L[Email Provider]
    K --> M[SMS Provider]
    K --> N[Push Provider]
```

The architecture separates request acceptance, scheduling, message processing, and actual delivery.

This allows each component to scale independently.

---

## 5.2 Requirement 1: Send notifications to individual users immediately or in the future

Let's understand how the system handles a normal notification request.

### Step 1: Request submission

An upstream service, such as the Order Service, submits a notification request through the API Gateway.

The request contains:

- User ID.
- Notification type.
- Delivery channel.
- Message template.
- Payload.
- Priority.
- Optional scheduled delivery time.
- Idempotency key.

### Step 2: Notification Service validates the request

The Notification Service validates:

- Whether the request is authenticated.
- Whether the user exists.
- Whether the requested channel is supported.
- Whether the payload is valid.
- Whether the idempotency key has already been used.

If the request is valid, the service creates a notification record.

### Step 3: Persist the notification

The notification is stored in the Notification Database.

Example:

```text
notification_id = notif_1001
user_id         = user_123
channel         = email
priority        = high
status          = accepted
```

We should not acknowledge a notification as accepted before it is durably recorded.

### Step 4: Immediate or scheduled processing

Now we have two possibilities.

**Case A: Immediate notification**

If `scheduled_at` is null or the scheduled time is in the past, the notification is ready for processing.

The Notification Service publishes a message to the Message Broker.

Example event:

```json
{
  "notification_id": "notif_1001",
  "user_id": "user_123",
  "channel": "email",
  "priority": "high"
}
```

**Case B: Scheduled notification**

If the notification is scheduled for a future time, the system stores it with a pending scheduled status.

The Scheduler Service is responsible for identifying notifications whose scheduled time has arrived.

It then publishes those notification tasks to the Message Broker.

### Step 5: Notification Workers process messages

Workers consume messages from the queue.

Before delivery, they:

1. Retrieve the notification details.
2. Check the user's latest preferences.
3. Check channel availability.
4. Check quiet hours and notification expiration.
5. Resolve the appropriate delivery provider.
6. Send the notification.

### Step 6: Update delivery status

After the provider responds, the worker updates the notification status.

Possible statuses include:

```text
ACCEPTED
SCHEDULED
QUEUED
PROCESSING
PROVIDER_ACCEPTED
DELIVERED
RETRY_PENDING
FAILED
CANCELLED
SUPPRESSED
```

The status `PROVIDER_ACCEPTED` means the provider accepted the request. It does not necessarily mean the recipient received or read the message.

### Sequence Diagram

```mermaid
sequenceDiagram
    participant O as Order Service
    participant API as API Gateway
    participant N as Notification Service
    participant DB as Notification DB
    participant Q as Message Queue
    participant W as Notification Worker
    participant P as Preference Service
    participant E as Email Provider

    O->>API: POST /notifications
    API->>N: Validate request
    N->>DB: Persist notification
    DB-->>N: Stored successfully
    N->>Q: Publish notification event
    N-->>O: 202 Accepted

    Q->>W: Consume notification
    W->>P: Check preferences
    P-->>W: Allowed
    W->>E: Send email
    E-->>W: Provider accepted
    W->>DB: Update delivery status
```

**Important design consideration:**

Publishing to the message queue and writing to the database are two separate operations.

If the database write succeeds but publishing to Kafka fails, the notification could remain stored without ever being processed.

We will address this using the Transactional Outbox Pattern in the reliability deep dive.

---

## 5.3 Requirement 2: Send campaigns to segments of users

Campaigns introduce a different scalability challenge.

Sending one notification to one user is relatively simple.

Sending the same notification to one million users requires us to expand the audience into individual delivery tasks without overwhelming the system.

### Step 1: Campaign submission

The Marketing Service submits a campaign request.

Example:

```json
{
  "campaign_id": "campaign_501",
  "audience": "active_users",
  "channel": "push",
  "template_id": "year_end_sale",
  "priority": "low",
  "scheduled_at": "2026-12-24T09:00:00Z"
}
```

### Step 2: Campaign Service stores the campaign

The Campaign Service stores the campaign definition.

It does not immediately create one million notification requests synchronously.

Instead, it creates a campaign execution task.

### Step 3: Audience expansion

The Campaign Service identifies all users matching the requested segment.

For example:

```sql
SELECT user_id
FROM users
WHERE account_status = 'ACTIVE';
```

For large datasets, we should not retrieve all users into application memory.

Instead, we use cursor-based pagination or database partitioning to process users in batches.

For example:

- Batch 1: 10,000 users.
- Batch 2: 10,000 users.
- Batch 3: 10,000 users.

Each batch produces individual notification delivery tasks.

### Step 4: Publish tasks to the Message Broker

Each notification task is published to the appropriate queue.

Example:

```json
{
  "notification_id": "notif_2001",
  "campaign_id": "campaign_501",
  "user_id": "user_123",
  "channel": "push",
  "priority": "low"
}
```

### Step 5: Workers process campaign notifications

Workers consume the tasks asynchronously and deliver the notifications through push providers.

The system can add more workers when campaign traffic increases.

### Campaign Architecture

```mermaid
flowchart TB
    A[Marketing Service]
    A --> B[Campaign API]
    B --> C[(Campaign DB)]
    C --> D[Campaign Scheduler]
    D --> E[Audience Expansion Service]
    E --> F[User Database]
    E --> G[Batch Generator]
    G --> H[Message Broker]
    H --> I[Worker Group]
    I --> J[Preference Check]
    J --> K[Push Provider]
    J --> L[Email Provider]
    J --> M[SMS Provider]
```

### Important considerations for campaigns

**A. Batch Processing**

Do not generate one million tasks in a single synchronous API request.

Process the audience in manageable batches.

**B. Backpressure**

If workers cannot process messages as quickly as the Campaign Service produces them, the queue will grow.

The Campaign Service should monitor queue depth and publish at a controlled rate.

**C. Campaign Rate Limiting**

The system should control the rate at which messages are submitted to external providers.

This prevents provider throttling and protects downstream systems.

**D. Campaign Isolation**

Promotional campaigns should not consume all worker capacity.

We should separate high-priority and low-priority notification workloads.

**E. Audience Consistency**

The system should define when the campaign audience is evaluated.

For example, it can create an audience snapshot at campaign execution time. This prevents users from entering or leaving the campaign unpredictably during batch processing.

However, notification preferences must still be checked immediately before dispatch.

---

## 5.4 Requirement 3: Manage user notification preferences

The system must respect user preferences before sending notifications.

Preferences determine whether a notification is allowed through a specific channel.

### Step 1: User updates preferences

A user updates preferences through the application.

For example:

```json
{
  "email": {
    "promotional": true,
    "transactional": true
  },
  "sms": {
    "promotional": false,
    "transactional": true
  },
  "push": {
    "promotional": true,
    "transactional": true
  }
}
```

The Preference Service stores these settings in the Preference Database.

### Step 2: Worker retrieves preferences

When a notification worker receives a task, it retrieves the user's current preferences.

For example:

```text
user_id = user_123
channel = sms
type = promotional
enabled = false
```

### Step 3: Apply preference rules

If the user has disabled that notification category through the selected channel, the system must suppress the notification.

The notification status becomes:

```text
status = SUPPRESSED
reason = USER_OPTED_OUT
```

### Step 4: Apply quiet hours

Suppose the user has configured:

```text
Quiet hours: 22:00 to 08:00
Timezone: Asia/Kolkata
```

If a non-urgent promotional notification arrives during this period, the system should reschedule it for the next permitted delivery window.

For example:

```text
Current time: 23:00
Next allowed time: 08:00
```

The notification is moved back to the scheduling system.

### Important consideration: Transactional vs promotional notifications

Not all notification types should be treated identically.

For example:

- Promotional SMS: suppressed if the user opted out.
- Transactional email: may be allowed even if promotional email is disabled.
- Security alert: may require delivery under separate policy rules.

However, the system must not assume that all transactional notifications bypass consent requirements. Legal, regulatory, and channel-specific rules take precedence.

### Preference caching

Checking the Preference Database for every notification can create substantial database load.

We can introduce Redis as a caching layer.

```mermaid
flowchart LR
    A[Notification Worker]
    A --> B[Redis Cache]
    B -->|Cache Hit| C[Preference Result]
    B -->|Cache Miss| D[Preference Database]
    D --> E[Update Cache]
    E --> C
```

The cache should have a suitable TTL and should be invalidated or updated when a user changes preferences.

For consent-sensitive rules, we should ensure that stale cached values cannot override a recent opt-out.

---

# 6. Potential Deep Dives

The basic architecture covers the main requirements.

However, a senior-level system design interview will typically explore the difficult distributed-systems problems hidden inside the architecture.

We will investigate three important questions.

## 6.1 Deep Dive 1: How do we guarantee an accepted notification is never dropped?

This is one of the most important reliability challenges.

### Understanding the problem

Consider this scenario:

1. The Order Service submits a notification.
2. The Notification Service stores it in the database.
3. The Notification Service attempts to publish it to Kafka.
4. Kafka is temporarily unavailable.
5. The service crashes.

The notification exists in the database, but no message was published to Kafka.

As a result, no worker processes it.

The notification is effectively stuck.

### Why does this happen?

Because the database write and message publication are two independent operations.

There is no automatic distributed transaction covering both systems.

We need a mechanism that ensures every accepted notification eventually becomes available for processing.

### Solution: Transactional Outbox Pattern

The Transactional Outbox Pattern solves this problem.

Instead of writing the notification to the database and publishing directly to Kafka, we write two records within the same database transaction:

1. Notification record.
2. Outbox event record.

Both writes either succeed or fail together.

### Architecture

```mermaid
flowchart TB
    A[Notification API]
    A --> B[Notification Service]

    B --> C[(Database)]

    subgraph Transaction
        C1[Notification Record]
        C2[Outbox Event]
    end

    C --> C1
    C --> C2

    C2 --> D[Outbox Publisher / CDC]
    D --> E[Kafka]
    E --> F[Notification Workers]
```

### Step-by-step execution

**Step 1: Begin database transaction**

The Notification Service starts a database transaction.

**Step 2: Insert notification**

```sql
INSERT INTO notifications (
    notification_id,
    user_id,
    channel,
    status
)
VALUES (
    'notif_1001',
    'user_123',
    'email',
    'ACCEPTED'
);
```

**Step 3: Insert outbox event**

```sql
INSERT INTO outbox_events (
    event_id,
    aggregate_id,
    event_type,
    payload,
    status
)
VALUES (
    'event_1001',
    'notif_1001',
    'NOTIFICATION_CREATED',
    '{"notification_id":"notif_1001"}',
    'PENDING'
);
```

**Step 4: Commit transaction**

Both records are committed together.

If either insert fails, the transaction rolls back.

The API can now safely return HTTP 202 Accepted.

**Step 5: Publish the outbox event**

A separate Outbox Publisher continuously reads pending events and publishes them to Kafka.

After successful publication, it marks the event as published.

Alternatively, Change Data Capture (CDC) can capture committed outbox records from the database transaction log and forward them to Kafka.

### What happens if the publisher crashes?

Consider the following scenario:

1. The publisher sends the event to Kafka.
2. Kafka successfully stores the event.
3. The publisher crashes before marking the outbox record as published.

After restarting, the publisher may send the same event again.

This creates a duplicate.

Therefore, the outbox pattern prevents event loss but does not automatically prevent duplicate publication.

Consumers must be idempotent.

### What happens if Kafka is unavailable?

The outbox records remain in the database.

The publisher retries once Kafka becomes available.

This ensures that accepted notification events are not silently lost because of temporary broker unavailability.

### Additional reliability mechanisms

**A. Database replication**

Replicate the Notification Database to protect against individual database-node failures.

**B. Durable message broker**

Use persistent Kafka topics with suitable replication and acknowledgement configurations.

**C. Consumer acknowledgements**

A consumer should commit its Kafka offset only after its processing state is safely persisted.

**D. Dead-Letter Queue**

If a notification repeatedly fails due to a permanent or exhausted retry condition, move it to a DLQ for investigation and controlled reprocessing.

**E. Monitoring**

Monitor:

- Pending outbox event count.
- Oldest unpublished event age.
- Kafka consumer lag.
- Retry queue depth.
- Dead-letter queue depth.

### Interview takeaway

The Transactional Outbox Pattern provides atomic persistence of the notification and its corresponding event.

It prevents the database-to-message-broker dual-write problem.

It does not provide exactly-once delivery to external providers. We still need idempotent processing and delivery tracking.

---

## 6.2 Deep Dive 2: How do we deliver high-priority notifications within five seconds, even during a campaign blast?

### Understanding the problem

Suppose the Marketing Service starts a campaign targeting one million users.

At the same time, the Authentication Service submits an OTP notification.

The campaign creates thousands of low-priority messages.

If both workloads share the same queue and workers, the OTP notification may wait behind promotional messages.

This is called queue contention or head-of-line blocking.

For an OTP, waiting several minutes is unacceptable.

### Why does this happen?

Consider a single FIFO queue:

```text
Queue:

Campaign Message 1
Campaign Message 2
Campaign Message 3
Campaign Message 4
...
OTP Notification
```

If the workers process messages sequentially, the OTP may be delayed.

We need to isolate workloads based on priority.

### Solution: Priority Queues

We introduce separate queues for different priority levels.

For example:

- High-priority queue.
- Normal-priority queue.
- Low-priority queue.

### Architecture

```mermaid
flowchart TB
    A[Notification Service]
    A --> B{Priority Router}

    B --> C[High Priority Queue]
    B --> D[Normal Priority Queue]
    B --> E[Low Priority Queue]

    C --> F[High Priority Workers]
    D --> G[Normal Workers]
    E --> H[Campaign Workers]

    F --> I[Provider Adapters]
    G --> I
    H --> I
```

Now the OTP notification is published to the high-priority queue.

Campaign messages are published to the low-priority queue.

The worker groups operate independently.

### Step-by-step execution

**Step 1: Assign notification priority**

When the notification request arrives, the Notification Service assigns a priority.

Example:

| Notification | Priority |
|---|---|
| OTP | High |
| Password reset | High |
| Payment confirmation | High |
| Order update | Normal |
| Promotional campaign | Low |

Priority should be determined by server-side business rules, not blindly trusted from an upstream request.

**Step 2: Route to the appropriate queue**

The Priority Router examines the notification priority and publishes the event to the corresponding queue.

**Step 3: Allocate independent workers**

High-priority notifications have dedicated workers.

Low-priority campaign messages have their own worker pool.

This prevents campaign traffic from exhausting the processing capacity reserved for critical messages.

**Step 4: Apply provider-level rate limiting**

Even if we have enough workers, the external SMS or push provider may have a rate limit.

Therefore, we should maintain channel-specific provider rate limits.

For example:

```text
SMS Provider: 1,000 requests/second
Email Provider: 5,000 requests/second
Push Provider: 10,000 requests/second
```

These are illustrative values. Actual limits depend on provider agreements and account quotas.

**Step 5: Monitor queue latency**

We should monitor:

- Queue waiting time.
- Message processing latency.
- Worker utilization.
- Provider response latency.
- Retry backlog.

### Why not just increase the number of workers?

Increasing worker count alone is insufficient.

If all messages share the same queue:

- Critical messages may still wait behind campaign messages.
- Promotional traffic can consume all database connections.
- Provider rate limits can still become a bottleneck.
- Additional workers may overload downstream systems.

Priority isolation gives critical workloads reserved capacity.

### Additional improvement: Weighted Fair Scheduling

A strict priority queue can starve low-priority messages if high-priority traffic is continuously heavy.

We can use weighted fair scheduling.

Example:

```text
High priority: 70% of worker capacity
Normal priority: 20%
Low priority: 10%
```

The system dynamically adjusts these allocations based on traffic and SLOs.

A separate reserved capacity pool can be maintained for critical notifications.

### Important limitation

A five-second delivery target is an SLO, not an absolute guarantee.

The notification system can control internal processing and provider submission latency.

It cannot fully control:

- External provider outages.
- Mobile carrier delays.
- Device connectivity.
- Operating-system notification delivery.
- User device availability.

### Interview takeaway

Use priority queues, independent worker pools, provider-level rate limiting, and queue-latency monitoring.

This ensures large campaigns cannot consume all resources needed for critical notifications.

---

## 6.3 Deep Dive 3: How do we prevent duplicate notifications when the system uses at-least-once delivery?

### Understanding the problem

Distributed message processing systems commonly use at-least-once delivery.

This means a message may be delivered more than once.

Consider this scenario:

1. A worker consumes a notification from Kafka.
2. It sends the email successfully.
3. The worker crashes before committing its Kafka offset.
4. Kafka delivers the same message to another worker.
5. The second worker sends the same email again.

The user receives duplicate emails.

This is a common problem in distributed systems.

### Why can't we simply use exactly-once delivery?

Exactly-once processing across an external email, SMS, or push provider is difficult.

Even if Kafka provides transactional processing for operations within Kafka, it cannot automatically make an external email provider participate in the same atomic transaction.

There is always a possibility of an ambiguous outcome.

For example:

The email provider successfully accepts an email, but the worker times out before receiving the response.

The worker cannot know whether the provider accepted the message.

Retrying may create a duplicate.

### Solution: Idempotency

An operation is idempotent if executing it multiple times produces the same logical result as executing it once.

We should introduce a stable idempotency key for every logical notification delivery.

Example:

```text
notification_id = notif_1001
idempotency_key = notif_1001_email
```

### Step 1: Check the idempotency key

Before processing the notification, the worker checks the Delivery Database.

```sql
SELECT status
FROM notification_deliveries
WHERE idempotency_key = 'notif_1001_email';
```

If the notification has already reached a terminal successful state, the worker skips sending it again.

### Step 2: Create a delivery record

If no existing delivery record exists, create one.

```sql
INSERT INTO notification_deliveries (
    notification_id,
    idempotency_key,
    channel,
    status
)
VALUES (
    'notif_1001',
    'notif_1001_email',
    'email',
    'PROCESSING'
)
ON CONFLICT (idempotency_key) DO NOTHING;
```

A unique database constraint is important because two workers may process the same event concurrently.

### Step 3: Send to the provider

The worker sends the message to the external provider.

If the provider supports idempotency keys, pass the same key to the provider.

This gives an additional layer of duplicate protection.

However, provider support and the duration of its idempotency window vary.

### Step 4: Update the status

After receiving a successful provider response:

```sql
UPDATE notification_deliveries
SET status = 'PROVIDER_ACCEPTED'
WHERE idempotency_key = 'notif_1001_email';
```

If the provider later supplies a delivery receipt, update the status to `DELIVERED`.

### What happens if the worker crashes?

Consider two cases.

**Case A: Worker crashes before sending the message**

The notification is not sent.

The next worker can safely retry it.

**Case B: Worker crashes after sending the message but before updating the database**

This is the difficult scenario.

The database still shows an incomplete processing state, but the provider may already have accepted the message.

If we retry, we may send a duplicate.

If we do not retry, we may lose a notification that was never actually accepted.

This is an ambiguous external side-effect problem.

### How can we reduce this risk?

1. Use provider-supported idempotency keys wherever available.
2. Use a stable delivery identifier across retries.
3. Persist provider response IDs whenever available.
4. Reconcile ambiguous attempts using provider status APIs or webhooks when supported.
5. Use a state machine to prevent concurrent delivery attempts.
6. Apply bounded retries with exponential backoff and jitter.

### Exponential Backoff

Instead of retrying immediately, the system increases the delay between retry attempts.

Example:

| Attempt | Retry delay |
|---|---:|
| 1 | 1 second |
| 2 | 2 seconds |
| 3 | 4 seconds |
| 4 | 8 seconds |
| 5 | 16 seconds |

We should also add random jitter to avoid large groups of workers retrying simultaneously.

### Dead-Letter Queue

If a notification continues to fail after the allowed retry attempts, it should be moved to a Dead-Letter Queue.

Example:

```text
Notification Queue
       |
       v
   Worker
       |
       v
   Provider
       |
       v
   Failure
       |
       v
 Retry Queue
       |
       v
 Max Attempts Reached
       |
       v
 Dead-Letter Queue
```

The DLQ allows engineers to investigate and selectively reprocess failed notifications.

### Important distinction: Delivery guarantees

| Delivery model | Meaning |
|---|---|
| At-most-once | A message is delivered zero or one time; loss is possible |
| At-least-once | A message is delivered one or more times; duplicates are possible |
| Exactly-once | Processing effects occur exactly once within a defined transactional boundary |

For external notification providers, we should generally design for at-least-once processing with idempotency and reconciliation.

We should not claim that our entire distributed notification system guarantees exactly-once delivery.

### Interview takeaway

Use a stable notification ID, idempotency keys, unique database constraints, provider-side deduplication where available, retry mechanisms, and reconciliation.

Exactly-once external delivery cannot be assumed merely because the message broker supports transactional features.

---

# 7. Final Design

Now let's combine all the components into one architecture.

Our final system supports:

1. Immediate notifications.
2. Scheduled notifications.
3. Bulk campaigns.
4. User notification preferences.
5. Priority-based processing.
6. Reliable message publication.
7. Retry mechanisms.
8. Duplicate prevention.
9. Multiple external delivery providers.

### Final Architecture Diagram

```mermaid
flowchart TB
    subgraph Clients
        A1[Order Service]
        A2[Payment Service]
        A3[Authentication Service]
        A4[Marketing Service]
    end

    A1 --> API
    A2 --> API
    A3 --> API
    A4 --> API

    API[API Gateway]
    API --> NS[Notification Service]
    API --> CS[Campaign Service]
    API --> PS[Preference Service]

    NS --> DB[(Notification Database)]
    NS --> OB[(Transactional Outbox)]

    OB --> PUB[Outbox Publisher / CDC]
    PUB --> K[Message Broker]

    CS --> CDB[(Campaign Database)]
    CDB --> ES[Audience Expansion]
    ES --> K

    SCH[Scheduler Service] --> DB
    SCH --> K

    PS --> PDB[(Preference Database)]
    PS --> RC[(Redis Cache)]

    K --> HQ[High Priority Queue]
    K --> NQ[Normal Priority Queue]
    K --> LQ[Low Priority Queue]

    HQ --> HW[High Priority Workers]
    NQ --> NW[Normal Workers]
    LQ --> LW[Campaign Workers]

    HW --> CHECK[Preference and Policy Check]
    NW --> CHECK
    LW --> CHECK

    CHECK --> PA[Provider Adapters]

    PA --> EMAIL[Email Provider]
    PA --> SMS[SMS Provider]
    PA --> PUSH[Push Provider]

    HW --> DDB[(Delivery Database)]
    NW --> DDB
    LW --> DDB

    PA --> DLQ[Dead Letter Queue]
```

### 7.1 Responsibilities of each component

| Component | Responsibility |
|---|---|
| API Gateway | Authentication, request routing and rate limiting |
| Notification Service | Accepts and validates individual notification requests |
| Campaign Service | Manages bulk campaign execution |
| Scheduler Service | Identifies notifications whose scheduled time has arrived |
| Notification Database | Stores notification details and processing state |
| Transactional Outbox | Reliably records events to be published |
| Outbox Publisher / CDC | Publishes persisted events to the message broker |
| Kafka | Buffers and distributes notification tasks |
| Priority Queues | Separate workloads based on importance |
| Notification Workers | Process notification tasks asynchronously |
| Preference Service | Retrieves and enforces user preferences |
| Redis | Caches frequently accessed preferences |
| Provider Adapters | Abstract external provider integrations |
| Delivery Database | Stores attempts and delivery states |
| Dead-Letter Queue | Stores messages that exhaust their retry policy |

### 7.2 Database selection

We can use a combination of relational databases, Redis, and a distributed message broker.

**PostgreSQL**

Use PostgreSQL for:

- Notification metadata.
- User preferences.
- Campaign metadata.
- Idempotency records.
- Delivery tracking.

It provides relational consistency and transactional support.

For large-scale deployments, notification and delivery tables can be partitioned by creation date or another appropriate access key.

**Redis**

Use Redis for:

- Caching notification preferences.
- Short-lived deduplication keys.
- Rate limiting.
- Temporary scheduling or coordination data.

Redis should not be the only durable record of an accepted notification.

**Kafka**

Use Kafka for:

- Asynchronous notification processing.
- Decoupling producers and consumers.
- Buffering campaign bursts.
- Independent worker scaling.
- Event distribution.

Kafka is not a replacement for the Notification Database.

The database stores the authoritative business state; Kafka transports processing events.

### 7.3 How does the system scale?

**Horizontal scaling**

We can independently scale:

- Notification API instances.
- Campaign expansion workers.
- Scheduler workers.
- Kafka consumers.
- Email workers.
- SMS workers.
- Push workers.

**Database scaling**

Use:

- Read replicas for read-heavy operations.
- Table partitioning for large notification history.
- Indexing on frequently queried columns.
- Archival of older records.
- Sharding when a single database can no longer meet capacity requirements.

**Message broker scaling**

Increase Kafka partitions and consumer instances according to workload.

A partitioning key should be selected carefully.

For example:

- `notification_id` distributes work.
- `user_id` can preserve per-user ordering when needed.
- `campaign_id` can create campaign-level grouping but may cause partition hotspots if used alone.

Do not assume that ordering across all notifications is necessary.

Most independent notifications can be processed concurrently.

### 7.4 Failure handling summary

| Failure | Handling mechanism |
|---|---|
| Notification API crashes | Multiple stateless instances |
| Database write fails | Transaction rollback; do not acknowledge acceptance |
| Kafka unavailable | Pending outbox records are retried |
| Worker crashes | Message redelivery and idempotent processing |
| Email provider unavailable | Retry with exponential backoff |
| SMS provider throttles requests | Provider-level rate limiting |
| Campaign creates excessive load | Batching and backpressure |
| Duplicate message consumed | Idempotency checks |
| Notification repeatedly fails | Dead-letter queue |
| Preference cache becomes stale | Cache invalidation and authoritative preference checks |
| User device token becomes invalid | Mark token invalid and stop using it |

---

# 8. Some Additional Deep Dives You Might Consider

The three major deep dives cover the most important architectural challenges. An interviewer may also explore the following areas.

### 8.1 How do we design the scheduling system for millions of notifications?

A simple solution is to store scheduled notifications in a database and periodically query:

```sql
SELECT notification_id
FROM notifications
WHERE status = 'SCHEDULED'
  AND scheduled_at <= NOW()
ORDER BY scheduled_at
LIMIT 1000;
```

However, repeatedly scanning a large table can become expensive.

Improvements:

- Index `scheduled_at` and `status`.
- Partition scheduled data appropriately.
- Use multiple scheduler workers with safe row claiming.
- Use database locking or atomic status transitions.
- Process notifications in batches.
- Publish due notifications to Kafka.

For very large workloads, use time buckets or a distributed timing-wheel approach.

Example:

```text
10:00 - Notifications scheduled for 10 AM
10:01 - Notifications scheduled for 10:01 AM
10:02 - Notifications scheduled for 10:02 AM
```

Workers process each time bucket when it becomes due.

A key requirement is that multiple scheduler instances must not independently publish the same scheduled notification without idempotent protection.

### 8.2 How do we handle provider failures?

We should introduce a provider abstraction layer.

For example:

```text
Email Adapter
    |
    +-- Provider A
    |
    +-- Provider B

SMS Adapter
    |
    +-- Provider A
    |
    +-- Provider B

Push Adapter
    |
    +-- FCM
    |
    +-- APNs
```

The Notification Worker does not need to know the implementation details of each external provider.

The adapter handles provider-specific request formats, authentication, response mapping, and error classification.

Provider failover should be carefully designed.

If a request has an ambiguous outcome, blindly retrying through another provider could create duplicate delivery.

### 8.3 How do we handle invalid device tokens?

Mobile push providers can return errors indicating that a device token is invalid or no longer registered.

The system should:

1. Identify the affected device token.
2. Mark it inactive.
3. Stop attempting future deliveries to that token.
4. Allow the user to register a new token.

One user may have several devices, so invalidating one device should not automatically disable push notifications for all the user's devices.

### 8.4 How do we handle multiple devices?

A user may have an Android phone, an iPhone, and a tablet.

The Push Delivery Worker retrieves all active device tokens belonging to the user.

It then delivers the notification to each eligible device.

The system should track delivery attempts per device, rather than assuming that one user corresponds to one push token.

### 8.5 How do we handle time zones and quiet hours?

Store timestamps in UTC.

Store the user's timezone separately using an IANA timezone identifier, such as:

```text
Asia/Kolkata
Europe/Berlin
America/New_York
```

Convert the current UTC timestamp into the user's local time before evaluating quiet hours.

Account for daylight-saving changes when calculating the next eligible delivery time.

### 8.6 How do we prevent one campaign from overwhelming the database?

Use:

- Batch processing.
- Bulk inserts.
- Connection pooling.
- Bounded worker concurrency.
- Queue backpressure.
- Separate campaign and transactional processing pools.

Avoid making one database query for every individual notification when the same information can be fetched in batches.

---

# 9. What Is Expected at Each Interview Level?

The depth expected depends on the seniority of the role.

## 9.1 Mid-Level Engineer

A mid-level candidate should be able to:

- Identify the functional and non-functional requirements.
- Design the basic notification architecture.
- Explain why a message queue is needed.
- Explain asynchronous processing.
- Design the database entities.
- Explain retries and basic failure handling.
- Explain how notifications are delivered through email, SMS, and push.

The candidate should be comfortable explaining the complete flow from an upstream service to an external provider.

## 9.2 Senior Engineer

A senior engineer should additionally be able to:

- Explain the Transactional Outbox Pattern.
- Design a scalable campaign processing pipeline.
- Explain queue partitioning and consumer scaling.
- Design priority-based processing.
- Handle provider rate limits.
- Explain idempotency and duplicate delivery.
- Design a robust scheduling mechanism.
- Discuss database partitioning and caching.
- Explain delivery guarantees and their limitations.

A senior candidate should be able to justify why a particular technology or design pattern is required.

## 9.3 Staff+ Engineer

A Staff-level candidate should additionally discuss:

- Multi-region architecture.
- Disaster recovery.
- Cross-region failover.
- Tenant isolation.
- Dynamic workload allocation.
- Global rate limiting.
- Provider redundancy.
- Cost optimization.
- Observability and SLOs.
- Compliance and consent enforcement.
- Campaign fairness and starvation prevention.
- Operational recovery and replay mechanisms.

The candidate should think about the platform as a shared infrastructure service used by multiple engineering teams.

---

# 10. Interview Preparation Checklist

Before considering this question complete, make sure you can explain the following without referring to your notes.

### Requirements and design

- [ ] Why is a centralized Notification System required?
- [ ] What are transactional and promotional notifications?
- [ ] What are the core functional requirements?
- [ ] What are the non-functional requirements?
- [ ] How do we estimate notification throughput?
- [ ] What are the core entities?
- [ ] What APIs should the system expose?

### Architecture

- [ ] Why do we need a Message Broker?
- [ ] Why should notification processing be asynchronous?
- [ ] How do immediate notifications work?
- [ ] How do scheduled notifications work?
- [ ] How do bulk campaigns work?
- [ ] How do we check user preferences?
- [ ] Why do we need provider adapters?

### Distributed systems

- [ ] What is the Transactional Outbox Pattern?
- [ ] What happens if Kafka is unavailable?
- [ ] How do we prevent notification loss?
- [ ] What is at-least-once delivery?
- [ ] What is idempotency?
- [ ] Why is exactly-once external delivery difficult?
- [ ] What is a Dead-Letter Queue?
- [ ] What is exponential backoff?

### Scalability and reliability

- [ ] How do we prioritize OTP notifications?
- [ ] How do we prevent campaigns from overwhelming workers?
- [ ] How do we handle provider rate limits?
- [ ] How do we scale Kafka consumers?
- [ ] How do we handle invalid device tokens?
- [ ] How do we monitor queue backlogs?
- [ ] How do we handle provider outages?

---

# 11. Final Interview Summary

The Notification System is a centralized, asynchronous messaging platform that accepts notification requests from upstream services and delivers them through email, SMS, and push providers.

The system uses a Notification Service to validate requests and persist notification metadata. A Transactional Outbox ensures that accepted notifications are reliably published to a message broker such as Kafka.

Immediate notifications are published directly to the broker, while scheduled notifications are released by a Scheduler Service when their delivery time arrives.

For bulk campaigns, a Campaign Service expands the target audience into individual notification tasks and publishes them in batches.

Notification Workers consume messages asynchronously, check user preferences, enforce quiet hours, and deliver messages through provider adapters.

To support reliability and scalability, the system uses priority queues, independent worker pools, provider-level rate limiting, idempotency, retries with exponential backoff, and Dead-Letter Queues.

**The three most important architectural concepts to remember are:**

1. Transactional Outbox Pattern — prevents notification events from being lost between database persistence and message publication.
2. Priority Queues and Workload Isolation — ensures critical notifications are not delayed by large promotional campaigns.
3. Idempotent Processing — prevents duplicate notification side effects when messages are delivered more than once.

The overall design separates notification acceptance, persistence, scheduling, asynchronous processing, and external delivery so that each component can scale and recover independently.

---

# 12. Further Reading

1. Hello Interview — Notification System Problem Breakdown: https://www.hellointerview.com/learn/system-design/problem-breakdowns/notification-system
2. AWS SNS — Fanout to SQS: https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html
3. AWS SNS — Dead-Letter Queues: https://docs.aws.amazon.com/sns/latest/dg/sns-dead-letter-queues.html
4. Microsoft Azure Architecture Center — Idempotent Consumer Pattern: https://learn.microsoft.com/en-us/azure/architecture/patterns/idempotent-consumer
5. AWS — SNS, SQS and EventBridge Decision Guide: https://docs.aws.amazon.com/decision-guides/latest/decision-guides/sns-or-sqs-or-eventbridge.html

