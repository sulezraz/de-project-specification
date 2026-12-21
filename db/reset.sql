-- Run ONLY when you want to wipe the warehouse completely
-- run the below script to drop the schema, just provide password when prompted
-- psql -h etl-postgres-db.cn08acekyfvo.eu-west-2.rds.amazonaws.com -p 5432 -U postgres -d postgres -f db/reset.sql

DROP SCHEMA IF EXISTS warehouse CASCADE;