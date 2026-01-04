-- Phase V Advanced Cloud Deployment
-- PostgreSQL Initialization Script
-- Creates schemas for all microservices

-- ==== Database Setup ====
-- Ensure main database exists (should be created by POSTGRES_DB env var)
-- Create schemas for services

-- ==== Task Service Schema ====
CREATE SCHEMA IF NOT EXISTS tasks_schema;

GRANT USAGE ON SCHEMA tasks_schema TO neondb_owner;
GRANT CREATE ON SCHEMA tasks_schema TO neondb_owner;

-- ==== Notification Service Schema ====
CREATE SCHEMA IF NOT EXISTS notifications_schema;

GRANT USAGE ON SCHEMA notifications_schema TO neondb_owner;
GRANT CREATE ON SCHEMA notifications_schema TO neondb_owner;

-- ==== Audit Service Schema ====
CREATE SCHEMA IF NOT EXISTS audit_schema;

GRANT USAGE ON SCHEMA audit_schema TO neondb_owner;
GRANT CREATE ON SCHEMA audit_schema TO neondb_owner;

-- ==== Extension Setup ====
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- ==== Default Privileges ====
ALTER DEFAULT PRIVILEGES IN SCHEMA tasks_schema GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO neondb_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA tasks_schema GRANT USAGE, SELECT ON SEQUENCES TO neondb_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA notifications_schema GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO neondb_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA notifications_schema GRANT USAGE, SELECT ON SEQUENCES TO neondb_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA audit_schema GRANT SELECT, INSERT ON TABLES TO neondb_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA audit_schema GRANT USAGE, SELECT ON SEQUENCES TO neondb_owner;
