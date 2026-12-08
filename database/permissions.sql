-- Role used by PostgREST to connect to PostgreSQL
CREATE SCHEMA IF NOT EXISTS analytics AUTHORIZATION ecommerce_user;

CREATE ROLE authenticator
WITH LOGIN PASSWORD 'authenticator_password'
NOINHERIT;

-- Anonymous read-only role
CREATE ROLE web_anon NOLOGIN;

-- Allow authenticator to switch to web_anon
GRANT web_anon TO authenticator;

-- Allow access to the dbt analytics schema
GRANT USAGE ON SCHEMA analytics TO web_anon;

-- Allow reading existing dbt models
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO web_anon;

-- Automatically grant read access to future dbt models
ALTER DEFAULT PRIVILEGES
FOR ROLE ecommerce_user
IN SCHEMA analytics
GRANT SELECT ON TABLES TO web_anon;