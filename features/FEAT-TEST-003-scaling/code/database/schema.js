// FEAT-TEST-003-scaling MongoDB Schema

// Collections
db.createCollection("records", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "email", "createdAt"],
      properties: {
        name: {
          bsonType: "string",
          description: "Name is required and must be a string"
        },
        email: {
          bsonType: "string",
          pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
          description: "Email must be a valid email address"
        },
        data: {
          bsonType: "object",
          description: "Additional data as JSON object"
        },
        status: {
          enum: ["active", "inactive", "pending"],
          description: "Status must be one of the enum values"
        },
        createdAt: {
          bsonType: "date",
          description: "Created timestamp"
        },
        updatedAt: {
          bsonType: "date",
          description: "Updated timestamp"
        }
      }
    }
  }
});

// Indexes
db.records.createIndex({ email: 1 }, { unique: true });
db.records.createIndex({ status: 1 });
db.records.createIndex({ createdAt: -1 });

// Audit logs collection
db.createCollection("audit_logs", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["action", "timestamp"],
      properties: {
        userId: { bsonType: "objectId" },
        action: { bsonType: "string" },
        resourceType: { bsonType: "string" },
        resourceId: { bsonType: "objectId" },
        details: { bsonType: "object" },
        timestamp: { bsonType: "date" }
      }
    }
  }
});

db.audit_logs.createIndex({ userId: 1 });
db.audit_logs.createIndex({ timestamp: -1 });
db.audit_logs.createIndex({ resourceType: 1, resourceId: 1 });
