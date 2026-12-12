-- QueryPilot AI - Dedicated Read-Only MySQL User Setup
-- Run this script as a MySQL administrator after loading mysql_schema.sql and mysql_seed.sql.
-- Replace 'change_this_readonly_password' with a strong local password before running.

CREATE USER IF NOT EXISTS 'querypilot_ro'@'localhost'
  IDENTIFIED BY 'change_this_readonly_password';

CREATE USER IF NOT EXISTS 'querypilot_ro'@'127.0.0.1'
  IDENTIFIED BY 'change_this_readonly_password';

REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'querypilot_ro'@'localhost';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'querypilot_ro'@'127.0.0.1';

GRANT SELECT ON querypilot.* TO 'querypilot_ro'@'localhost';
GRANT SELECT ON querypilot.* TO 'querypilot_ro'@'127.0.0.1';

FLUSH PRIVILEGES;

-- Verification:
-- SHOW GRANTS FOR 'querypilot_ro'@'localhost';
