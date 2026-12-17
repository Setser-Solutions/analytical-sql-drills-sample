#!/usr/bin/env python3
"""
seed_datasets.py
Deterministic synthetic dataset builder for the 60-drill Analytical SQL Workbook.

Schemas built:
  1. B2B SaaS Event Stream:       saas_accounts (12 rows), saas_events (30 rows)
  2. Multi-Currency Order Ledger: fx_rates (13 rows), orders (16 rows), quarterly_targets (6 rows)
  3. IoT Sensor Time-Series:      iot_devices (6 rows), iot_state_changes (9 rows), iot_readings (24 rows)

Usage:
  python seed_datasets.py --db workbook.duckdb
"""

from __future__ import annotations

import argparse
import duckdb


DDL_SQL = """
DROP TABLE IF EXISTS iot_readings;
DROP TABLE IF EXISTS iot_state_changes;
DROP TABLE IF EXISTS iot_devices;
DROP TABLE IF EXISTS quarterly_targets;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS fx_rates;
DROP TABLE IF EXISTS saas_events;
DROP TABLE IF EXISTS saas_accounts;

CREATE TABLE saas_accounts (
    account_id        INTEGER PRIMARY KEY,
    account_name      VARCHAR NOT NULL,
    parent_account_id INTEGER,
    plan_tier         VARCHAR NOT NULL,
    industry          VARCHAR NOT NULL,
    mrr_usd           DECIMAL(10, 2) NOT NULL,
    signup_date       DATE NOT NULL,
    account_meta      VARCHAR NOT NULL
);

CREATE TABLE saas_events (
    event_id    INTEGER PRIMARY KEY,
    account_id  INTEGER NOT NULL,
    user_id     VARCHAR NOT NULL,
    event_ts    TIMESTAMP NOT NULL,
    event_type  VARCHAR NOT NULL,
    page_path   VARCHAR NOT NULL,
    duration_ms INTEGER,
    properties  VARCHAR NOT NULL,
    tags        VARCHAR[] NOT NULL
);

CREATE TABLE fx_rates (
    currency     VARCHAR NOT NULL,
    effective_ts TIMESTAMP NOT NULL,
    usd_rate     DECIMAL(12, 6) NOT NULL,
    PRIMARY KEY (currency, effective_ts)
);

CREATE TABLE orders (
    order_id        INTEGER PRIMARY KEY,
    account_id      INTEGER NOT NULL,
    region          VARCHAR NOT NULL,
    order_ts        TIMESTAMP NOT NULL,
    currency        VARCHAR NOT NULL,
    gross_amount    DECIMAL(12, 2) NOT NULL,
    discount_amount DECIMAL(12, 2) NOT NULL,
    status          VARCHAR NOT NULL,
    line_items      STRUCT(
                        sku VARCHAR,
                        category VARCHAR,
                        qty INTEGER,
                        unit_price DECIMAL(10, 2)
                    )[] NOT NULL,
    payment_meta    VARCHAR NOT NULL
);

CREATE TABLE quarterly_targets (
    region    VARCHAR NOT NULL,
    plan_tier VARCHAR NOT NULL,
    q1_usd    DECIMAL(12, 2) NOT NULL,
    q2_usd    DECIMAL(12, 2) NOT NULL,
    q3_usd    DECIMAL(12, 2) NOT NULL,
    q4_usd    DECIMAL(12, 2),
    PRIMARY KEY (region, plan_tier)
);

CREATE TABLE iot_devices (
    device_id        VARCHAR PRIMARY KEY,
    site_id          VARCHAR NOT NULL,
    parent_device_id VARCHAR,
    device_type      VARCHAR NOT NULL,
    firmware_ver     VARCHAR NOT NULL,
    installed_date   DATE NOT NULL,
    calibration      STRUCT(
                         offset_c DOUBLE,
                         scale_factor DOUBLE,
                         thresholds DOUBLE[]
                     ) NOT NULL
);

CREATE TABLE iot_state_changes (
    device_id   VARCHAR NOT NULL,
    change_ts   TIMESTAMP NOT NULL,
    op_mode     VARCHAR NOT NULL,
    operator_id VARCHAR NOT NULL,
    PRIMARY KEY (device_id, change_ts)
);

CREATE TABLE iot_readings (
    reading_id     INTEGER PRIMARY KEY,
    device_id      VARCHAR NOT NULL,
    reading_ts     TIMESTAMP NOT NULL,
    temp_c         DOUBLE,
    vibration_mm_s DOUBLE NOT NULL,
    pressure_kpa   DOUBLE NOT NULL,
    status_code    INTEGER NOT NULL,
    diagnostics    VARCHAR NOT NULL
);
"""

SEED_SQL = """
INSERT INTO saas_accounts VALUES
  (101, 'Acme Global',        NULL, 'Enterprise', 'Manufacturing', 5000.00, DATE '2025-01-10', '{"csm":"Elena","sla":{"uptime":99.95,"tier":"gold"},"features":["sso","audit","api"]}'),
  (102, 'Acme North America',  101, 'Enterprise', 'Manufacturing', 2500.00, DATE '2025-02-15', '{"csm":"Elena","sla":{"uptime":99.9,"tier":"gold"},"features":["sso","api"]}'),
  (103, 'Acme Europe',         101, 'Growth',     'Manufacturing', 1500.00, DATE '2025-03-01', '{"csm":"Marcus","sla":{"uptime":99.5,"tier":"silver"},"features":["api"]}'),
  (104, 'Acme DACH',           103, 'Starter',    'Manufacturing',  600.00, DATE '2025-04-12', '{"csm":"Marcus","sla":{"uptime":99.0,"tier":"bronze"},"features":["export"]}'),
  (105, 'Globex Corp',        NULL, 'Enterprise', 'FinTech',       8000.00, DATE '2025-01-20', '{"csm":"Priya","sla":{"uptime":99.99,"tier":"platinum"},"features":["sso","audit","api","rbac"]}'),
  (106, 'Globex UK',           105, 'Growth',     'FinTech',       2200.00, DATE '2025-05-05', '{"csm":"Priya","sla":{"uptime":99.5,"tier":"silver"},"features":["sso","api"]}'),
  (107, 'Initech LLC',        NULL, 'Growth',     'SaaS',          1800.00, DATE '2025-02-28', '{"csm":"Marcus","sla":{"uptime":99.5,"tier":"silver"},"features":["api","export"]}'),
  (108, 'Soylent Systems',    NULL, 'Starter',    'BioTech',        450.00, DATE '2025-06-15', '{"csm":"Elena","sla":{"uptime":99.0,"tier":"bronze"},"features":["export"]}'),
  (109, 'Umbrella Health',    NULL, 'Enterprise', 'Healthcare',    6500.00, DATE '2025-03-18', '{"csm":"Priya","sla":{"uptime":99.95,"tier":"gold"},"features":["sso","audit","rbac"]}'),
  (110, 'Umbrella Clinics',    109, 'Starter',    'Healthcare',     750.00, DATE '2025-07-01', '{"csm":"Priya","sla":{"uptime":99.0,"tier":"bronze"},"features":[]}'),
  (111, 'Massive Dynamic',    NULL, 'Enterprise', 'Aerospace',     9500.00, DATE '2025-01-05', '{"csm":"Elena","sla":{"uptime":99.99,"tier":"platinum"},"features":["sso","audit","api","rbac"]}'),
  (112, 'Hooli Labs',         NULL, 'Growth',     'SaaS',          1800.00, DATE '2025-08-10', '{"csm":"Marcus","sla":{"uptime":99.5,"tier":"silver"},"features":["api","webhooks"]}');

INSERT INTO saas_events VALUES
  ( 1, 101, 'u_101a', TIMESTAMP '2026-02-01 09:00:00', 'signup_start',      '/signup',             1200, '{"browser":"Chrome","step":1,"latency_ms":110}',                  ['onboarding','web']),
  ( 2, 101, 'u_101a', TIMESTAMP '2026-02-01 09:05:00', 'workspace_created', '/setup/workspace',    2400, '{"browser":"Chrome","step":2,"latency_ms":180}',                  ['onboarding','core']),
  ( 3, 101, 'u_101a', TIMESTAMP '2026-02-01 09:14:00', 'integration_added', '/setup/integrations', 3100, '{"browser":"Chrome","step":3,"provider":"slack","latency_ms":250}', ['onboarding','integration']),
  ( 4, 101, 'u_101a', TIMESTAMP '2026-02-01 09:22:00', 'invite_sent',       '/setup/team',         1500, '{"browser":"Chrome","step":4,"invites":3,"latency_ms":140}',       ['onboarding','growth']),
  ( 5, 101, 'u_101a', TIMESTAMP '2026-02-01 10:15:00', 'query_run',         '/workbench',          4200, '{"browser":"Chrome","rows_scanned":50000,"latency_ms":320}',       ['analytics','core']),
  ( 6, 101, 'u_101a', TIMESTAMP '2026-02-01 10:28:00', 'dashboard_saved',   '/dashboards',         1900, '{"browser":"Chrome","widgets":4,"latency_ms":150}',                ['analytics','collab']),
  ( 7, 101, 'u_101b', TIMESTAMP '2026-02-01 11:00:00', 'query_run',         '/workbench',          3800, '{"browser":"Firefox","rows_scanned":120000,"latency_ms":410}',     ['analytics','core']),
  ( 8, 101, 'u_101b', TIMESTAMP '2026-02-01 11:12:00', 'export_csv',        '/workbench',          2100, '{"browser":"Firefox","rows_exported":5000,"latency_ms":290}',      ['analytics','sec_audit']),
  ( 9, 105, 'u_105a', TIMESTAMP '2026-02-01 08:30:00', 'signup_start',      '/signup',             1100, '{"browser":"Safari","step":1,"latency_ms":95}',                   ['onboarding','web']),
  (10, 105, 'u_105a', TIMESTAMP '2026-02-01 08:36:00', 'workspace_created', '/setup/workspace',    2000, '{"browser":"Safari","step":2,"latency_ms":160}',                  ['onboarding','core']),
  (11, 105, 'u_105a', TIMESTAMP '2026-02-01 08:48:00', 'integration_added', '/setup/integrations', 2900, '{"browser":"Safari","step":3,"provider":"github","latency_ms":230}', ['onboarding','integration']),
  (12, 105, 'u_105a', TIMESTAMP '2026-02-01 08:55:00', 'invite_sent',       '/setup/team',         1300, '{"browser":"Safari","step":4,"invites":5,"latency_ms":120}',       ['onboarding','growth']),
  (13, 105, 'u_105a', TIMESTAMP '2026-02-01 09:50:00', 'query_run',         '/workbench',          5100, '{"browser":"Safari","rows_scanned":250000,"latency_ms":520}',      ['analytics','core','sec_audit']),
  (14, 105, 'u_105a', TIMESTAMP '2026-02-01 09:50:00', 'query_run',         '/workbench',          5100, '{"browser":"Safari","rows_scanned":250000,"latency_ms":520}',      ['analytics','core','sec_audit']),
  (15, 107, 'u_107a', TIMESTAMP '2026-02-02 14:00:00', 'signup_start',      '/signup',             1400, '{"browser":"Chrome","step":1,"latency_ms":130}',                  ['onboarding','web']),
  (16, 107, 'u_107a', TIMESTAMP '2026-02-02 14:09:00', 'workspace_created', '/setup/workspace',    2600, '{"browser":"Chrome","step":2,"latency_ms":195}',                  ['onboarding','core']),
  (17, 107, 'u_107a', TIMESTAMP '2026-02-02 14:25:00', 'integration_added', '/setup/integrations', 3400, '{"browser":"Chrome","step":3,"provider":"jira","latency_ms":275}',  ['onboarding','integration']),
  (18, 107, 'u_107a', TIMESTAMP '2026-02-02 15:10:00', 'query_run',         '/workbench',          NULL, '{"browser":"Chrome","rows_scanned":15000,"latency_ms":210}',       ['analytics','core']),
  (19, 108, 'u_108a', TIMESTAMP '2026-02-03 10:00:00', 'signup_start',      '/signup',             1600, '{"browser":"Edge","step":1,"latency_ms":145}',                    ['onboarding','web']),
  (20, 108, 'u_108a', TIMESTAMP '2026-02-03 10:18:00', 'workspace_created', '/setup/workspace',    2800, '{"browser":"Edge","step":2,"latency_ms":205}',                    ['onboarding','core']),
  (21, 109, 'u_109a', TIMESTAMP '2026-02-03 11:00:00', 'signup_start',      '/signup',             1250, '{"browser":"Chrome","step":1,"latency_ms":115}',                  ['onboarding','web']),
  (22, 109, 'u_109a', TIMESTAMP '2026-02-03 11:10:00', 'invite_sent',       '/setup/team',         1450, '{"browser":"Chrome","step":4,"invites":2,"latency_ms":135}',       ['onboarding','growth']),
  (23, 109, 'u_109a', TIMESTAMP '2026-02-03 11:20:00', 'query_run',         '/workbench',          4600, '{"browser":"Chrome","rows_scanned":90000,"latency_ms":390}',       ['analytics','sec_phi']),
  (24, 111, 'u_111a', TIMESTAMP '2026-02-04 07:00:00', 'signup_start',      '/signup',             1050, '{"browser":"Chrome","step":1,"latency_ms":90}',                   ['onboarding','web']),
  (25, 111, 'u_111a', TIMESTAMP '2026-02-04 07:04:00', 'workspace_created', '/setup/workspace',    1950, '{"browser":"Chrome","step":2,"latency_ms":155}',                  ['onboarding','core']),
  (26, 111, 'u_111a', TIMESTAMP '2026-02-04 07:11:00', 'integration_added', '/setup/integrations', 2750, '{"browser":"Chrome","step":3,"provider":"snowflake","latency_ms":240}', ['onboarding','integration']),
  (27, 111, 'u_111a', TIMESTAMP '2026-02-04 07:19:00', 'invite_sent',       '/setup/team',         1350, '{"browser":"Chrome","step":4,"invites":8,"latency_ms":125}',       ['onboarding','growth']),
  (28, 111, 'u_111a', TIMESTAMP '2026-02-04 07:29:00', 'query_run',         '/workbench',          6200, '{"browser":"Chrome","rows_scanned":500000,"latency_ms":640}',      ['analytics','core','sec_audit']),
  (29, 112, 'u_112a', TIMESTAMP '2026-02-05 16:00:00', 'query_run',         '/workbench',          NULL, '{"browser":"Firefox","rows_scanned":30000,"latency_ms":260}',      ['analytics','core']),
  (30, 112, 'u_112a', TIMESTAMP '2026-02-05 16:15:00', 'dashboard_saved',   '/dashboards',         2200, '{"browser":"Firefox","widgets":6,"latency_ms":175}',               ['analytics','collab']);

INSERT INTO fx_rates VALUES
  ('USD', TIMESTAMP '2026-01-01 00:00:00', 1.000000),
  ('EUR', TIMESTAMP '2026-01-01 00:00:00', 1.080000),
  ('EUR', TIMESTAMP '2026-01-15 12:00:00', 1.100000),
  ('EUR', TIMESTAMP '2026-02-01 08:00:00', 1.090000),
  ('EUR', TIMESTAMP '2026-02-20 16:00:00', 1.120000),
  ('GBP', TIMESTAMP '2026-01-01 00:00:00', 1.260000),
  ('GBP', TIMESTAMP '2026-01-20 09:00:00', 1.280000),
  ('GBP', TIMESTAMP '2026-02-10 14:00:00', 1.250000),
  ('GBP', TIMESTAMP '2026-03-01 00:00:00', 1.300000),
  ('JPY', TIMESTAMP '2026-01-01 00:00:00', 0.006800),
  ('JPY', TIMESTAMP '2026-01-25 00:00:00', 0.006500),
  ('JPY', TIMESTAMP '2026-02-15 00:00:00', 0.006700),
  ('CAD', TIMESTAMP '2026-02-01 00:00:00', 0.740000);

INSERT INTO orders VALUES
  (1001, 101, 'NA',   TIMESTAMP '2026-01-05 10:00:00', 'USD',    5000.00,   500.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':4000.00},{'sku':'ADD-SSO','category':'addon','qty':2,'unit_price':500.00}], '{"method":"wire","net_days":30,"gateway_fee_pct":0.5}'),
  (1002, 102, 'NA',   TIMESTAMP '2026-01-10 14:30:00', 'CAD',    2000.00,     0.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':2000.00}],                                                                      '{"method":"card","net_days":0,"gateway_fee_pct":2.9}'),
  (1003, 103, 'EMEA', TIMESTAMP '2026-01-15 11:30:00', 'EUR',    1500.00,   100.00, 'completed', [{'sku':'PLAN-GRW','category':'subscription','qty':1,'unit_price':1500.00}],                                                                      '{"method":"sepa","net_days":15,"gateway_fee_pct":0.8}'),
  (1004, 103, 'EMEA', TIMESTAMP '2026-01-15 12:00:00', 'EUR',     800.00,     0.00, 'completed', [{'sku':'ADD-API','category':'addon','qty':2,'unit_price':400.00}],                                                                               '{"method":"sepa","net_days":15,"gateway_fee_pct":0.8}'),
  (1005, 104, 'EMEA', TIMESTAMP '2026-01-22 09:15:00', 'EUR',     600.00,    50.00, 'refunded',  [{'sku':'PLAN-STR','category':'subscription','qty':1,'unit_price':600.00}],                                                                       '{"method":"card","net_days":0,"gateway_fee_pct":2.9}'),
  (1006, 105, 'NA',   TIMESTAMP '2026-01-25 16:00:00', 'USD',    8000.00,   800.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':6500.00},{'sku':'ADD-RBAC','category':'addon','qty':3,'unit_price':500.00}],    '{"method":"wire","net_days":30,"gateway_fee_pct":0.5}'),
  (1007, 106, 'EMEA', TIMESTAMP '2026-01-28 10:45:00', 'GBP',    2000.00,   200.00, 'completed', [{'sku':'PLAN-GRW','category':'subscription','qty':1,'unit_price':1500.00},{'sku':'SVC-ONB','category':'services','qty':1,'unit_price':500.00}],  '{"method":"bacs","net_days":15,"gateway_fee_pct":0.7}'),
  (1008, 107, 'NA',   TIMESTAMP '2026-02-02 11:00:00', 'USD',    1800.00,     0.00, 'completed', [{'sku':'PLAN-GRW','category':'subscription','qty':1,'unit_price':1800.00}],                                                                      '{"method":"card","net_days":0,"gateway_fee_pct":2.9}'),
  (1009, 108, 'NA',   TIMESTAMP '2026-02-05 15:20:00', 'USD',     450.00,     0.00, 'pending',   [{'sku':'PLAN-STR','category':'subscription','qty':1,'unit_price':450.00}],                                                                       '{"method":"card","net_days":0,"gateway_fee_pct":2.9}'),
  (1010, 109, 'NA',   TIMESTAMP '2026-02-12 09:30:00', 'USD',    6500.00,   500.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':5500.00},{'sku':'SVC-ONB','category':'services','qty':2,'unit_price':500.00}],  '{"method":"wire","net_days":45,"gateway_fee_pct":0.5}'),
  (1011, 106, 'EMEA', TIMESTAMP '2026-02-14 13:00:00', 'GBP',    1200.00,     0.00, 'completed', [{'sku':'ADD-SSO','category':'addon','qty':2,'unit_price':600.00}],                                                                               '{"method":"bacs","net_days":15,"gateway_fee_pct":0.7}'),
  (1012, 111, 'APAC', TIMESTAMP '2026-02-18 04:00:00', 'JPY', 1000000.00, 50000.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':800000.00},{'sku':'SVC-ONB','category':'services','qty':1,'unit_price':200000.00}], '{"method":"wire","net_days":30,"gateway_fee_pct":0.6}'),
  (1013, 101, 'NA',   TIMESTAMP '2026-02-22 10:00:00', 'USD',    2500.00,     0.00, 'completed', [{'sku':'SVC-ONB','category':'services','qty':5,'unit_price':500.00}],                                                                            '{"method":"wire","net_days":30,"gateway_fee_pct":0.5}'),
  (1014, 103, 'EMEA', TIMESTAMP '2026-02-25 17:00:00', 'EUR',    1500.00,     0.00, 'completed', [{'sku':'PLAN-GRW','category':'subscription','qty':1,'unit_price':1500.00}],                                                                      '{"method":"sepa","net_days":15,"gateway_fee_pct":0.8}'),
  (1015, 112, 'APAC', TIMESTAMP '2026-03-02 06:30:00', 'JPY',  300000.00,     0.00, 'completed', [{'sku':'PLAN-GRW','category':'subscription','qty':1,'unit_price':300000.00}],                                                                    '{"method":"card","net_days":0,"gateway_fee_pct":3.1}'),
  (1016, 111, 'APAC', TIMESTAMP '2026-03-05 08:00:00', 'USD',    9500.00,   500.00, 'completed', [{'sku':'PLAN-ENT','category':'subscription','qty':1,'unit_price':9500.00}],                                                                      '{"method":"wire","net_days":30,"gateway_fee_pct":0.5}');

INSERT INTO quarterly_targets VALUES
  ('NA',   'Enterprise', 20000.00, 22000.00, 25000.00, 30000.00),
  ('NA',   'Growth',      6000.00,  7000.00,  8000.00,  9500.00),
  ('EMEA', 'Enterprise', 12000.00, 13500.00, 15000.00, 18000.00),
  ('EMEA', 'Growth',      8000.00,  8500.00,  9000.00, 10500.00),
  ('APAC', 'Enterprise', 15000.00, 16500.00, 18000.00, 21000.00),
  ('APAC', 'Starter',     2000.00,  2500.00,  3000.00,     NULL);

INSERT INTO iot_devices VALUES
  ('GW-A1',    'SITE-A', NULL,      'gateway',        '3.2.0', DATE '2025-06-01', {'offset_c':  0.0, 'scale_factor': 1.00, 'thresholds': [70.0, 85.0]}),
  ('CTRL-A1',  'SITE-A', 'GW-A1',   'controller',     '3.1.4', DATE '2025-06-01', {'offset_c': -0.5, 'scale_factor': 1.02, 'thresholds': [75.0, 90.0]}),
  ('SNS-A101', 'SITE-A', 'CTRL-A1', 'turbine_sensor', '2.4.1', DATE '2025-06-15', {'offset_c': -1.0, 'scale_factor': 1.05, 'thresholds': [80.0, 95.0]}),
  ('SNS-A102', 'SITE-A', 'CTRL-A1', 'turbine_sensor', '2.4.0', DATE '2025-06-15', {'offset_c':  0.5, 'scale_factor': 0.98, 'thresholds': [80.0, 95.0]}),
  ('GW-B1',    'SITE-B', NULL,      'gateway',        '3.2.0', DATE '2025-08-10', {'offset_c':  0.0, 'scale_factor': 1.00, 'thresholds': [70.0, 85.0]}),
  ('SNS-B201', 'SITE-B', 'GW-B1',   'turbine_sensor', '2.4.1', DATE '2025-08-12', {'offset_c': -0.2, 'scale_factor': 1.01, 'thresholds': [78.0, 92.0]});

INSERT INTO iot_state_changes VALUES
  ('SNS-A101', TIMESTAMP '2026-03-01 08:00:00', 'IDLE',      'op_1'),
  ('SNS-A101', TIMESTAMP '2026-03-01 08:10:00', 'RUN',       'op_1'),
  ('SNS-A101', TIMESTAMP '2026-03-01 08:35:00', 'OVERDRIVE', 'op_2'),
  ('SNS-A101', TIMESTAMP '2026-03-01 09:00:00', 'MAINT',     'op_2'),
  ('SNS-A102', TIMESTAMP '2026-03-01 08:00:00', 'RUN',       'op_1'),
  ('SNS-A102', TIMESTAMP '2026-03-01 08:40:00', 'IDLE',      'op_3'),
  ('SNS-B201', TIMESTAMP '2026-03-01 08:15:00', 'RUN',       'op_4'),
  ('SNS-B201', TIMESTAMP '2026-03-01 08:45:00', 'OVERDRIVE', 'op_4'),
  ('SNS-B201', TIMESTAMP '2026-03-01 09:10:00', 'IDLE',      'op_4');

INSERT INTO iot_readings VALUES
  ( 1, 'SNS-A101', TIMESTAMP '2026-03-01 08:02:00', 68.0, 2.1, 101.2, 0, '{"rpm":1800,"err":null,"harmonics":[1.1,0.4]}'),
  ( 2, 'SNS-A101', TIMESTAMP '2026-03-01 08:08:00', 70.0, 2.3, 101.5, 0, '{"rpm":1850,"err":null,"harmonics":[1.2,0.5]}'),
  ( 3, 'SNS-A101', TIMESTAMP '2026-03-01 08:12:00', 76.0, 3.4, 103.0, 0, '{"rpm":2400,"err":null,"harmonics":[1.8,0.7]}'),
  ( 4, 'SNS-A101', TIMESTAMP '2026-03-01 08:18:00', NULL, 3.6, 103.4, 1, '{"rpm":2450,"err":"TEMP_DROPOUT","harmonics":[1.9,0.8]}'),
  ( 5, 'SNS-A101', TIMESTAMP '2026-03-01 08:25:00', 82.0, 4.1, 104.8, 1, '{"rpm":2600,"err":"HIGH_TEMP","harmonics":[2.3,1.1]}'),
  ( 6, 'SNS-A101', TIMESTAMP '2026-03-01 08:38:00', 91.0, 5.8, 107.2, 2, '{"rpm":3100,"err":"OVERHEAT","harmonics":[3.5,1.9]}'),
  ( 7, 'SNS-A101', TIMESTAMP '2026-03-01 08:44:00', 96.0, 6.4, 108.5, 2, '{"rpm":3200,"err":"OVERHEAT","harmonics":[4.0,2.2]}'),
  ( 8, 'SNS-A101', TIMESTAMP '2026-03-01 08:52:00', 88.0, 4.9, 105.6, 1, '{"rpm":2800,"err":"HIGH_TEMP","harmonics":[2.7,1.3]}'),
  ( 9, 'SNS-A101', TIMESTAMP '2026-03-01 09:05:00', 72.0, 1.5, 101.0, 0, '{"rpm":1200,"err":null,"harmonics":[0.8,0.2]}'),
  (10, 'SNS-A102', TIMESTAMP '2026-03-01 08:05:00', 74.0, 2.8, 102.0, 0, '{"rpm":2200,"err":null,"harmonics":[1.4,0.6]}'),
  (11, 'SNS-A102', TIMESTAMP '2026-03-01 08:15:00', 75.0, 2.9, 102.2, 0, '{"rpm":2220,"err":null,"harmonics":[1.5,0.6]}'),
  (12, 'SNS-A102', TIMESTAMP '2026-03-01 08:25:00', 75.0, 3.0, 102.4, 0, '{"rpm":2250,"err":null,"harmonics":[1.5,0.7]}'),
  (13, 'SNS-A102', TIMESTAMP '2026-03-01 08:35:00', 79.0, 3.5, 103.1, 0, '{"rpm":2350,"err":null,"harmonics":[1.7,0.8]}'),
  (14, 'SNS-A102', TIMESTAMP '2026-03-01 08:55:00', 69.0, 1.9, 101.1, 0, '{"rpm":1500,"err":null,"harmonics":[0.9,0.3]}'),
  (15, 'SNS-A102', TIMESTAMP '2026-03-01 09:05:00', NULL, 1.8, 101.0, 1, '{"rpm":1480,"err":"TEMP_DROPOUT","harmonics":[0.9,0.3]}'),
  (16, 'SNS-A102', TIMESTAMP '2026-03-01 09:15:00', 67.0, 1.7, 100.9, 0, '{"rpm":1450,"err":null,"harmonics":[0.8,0.3]}'),
  (17, 'SNS-A102', TIMESTAMP '2026-03-01 09:25:00', 66.0, 1.6, 100.8, 0, '{"rpm":1420,"err":null,"harmonics":[0.8,0.2]}'),
  (18, 'SNS-B201', TIMESTAMP '2026-03-01 08:05:00', 65.0, 1.8, 100.5, 0, '{"rpm":1600,"err":null,"harmonics":[1.0,0.3]}'),
  (19, 'SNS-B201', TIMESTAMP '2026-03-01 08:12:00', 67.0, 2.0, 100.8, 0, '{"rpm":1700,"err":null,"harmonics":[1.1,0.4]}'),
  (20, 'SNS-B201', TIMESTAMP '2026-03-01 08:20:00', 77.0, 3.2, 102.9, 0, '{"rpm":2400,"err":null,"harmonics":[1.8,0.8]}'),
  (21, 'SNS-B201', TIMESTAMP '2026-03-01 08:32:00', 81.0, 3.9, 104.0, 1, '{"rpm":2580,"err":"HIGH_TEMP","harmonics":[2.2,1.0]}'),
  (22, 'SNS-B201', TIMESTAMP '2026-03-01 08:48:00', 89.0, 5.1, 106.3, 1, '{"rpm":2950,"err":"HIGH_TEMP","harmonics":[3.1,1.5]}'),
  (23, 'SNS-B201', TIMESTAMP '2026-03-01 08:56:00', 94.0, 6.0, 107.9, 2, '{"rpm":3150,"err":"OVERHEAT","harmonics":[3.8,2.0]}'),
  (24, 'SNS-B201', TIMESTAMP '2026-03-01 09:15:00', 71.0, 2.0, 101.3, 0, '{"rpm":1550,"err":null,"harmonics":[1.0,0.4]}');
"""

EXPECTED_TABLE_COUNTS = {
    "saas_accounts": 12,
    "saas_events": 30,
    "fx_rates": 13,
    "orders": 16,
    "quarterly_targets": 6,
    "iot_devices": 6,
    "iot_state_changes": 9,
    "iot_readings": 24,
}


def seed_all(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Execute DDL and deterministic seed inserts on an active DuckDB connection."""
    con.execute(DDL_SQL)
    con.execute(SEED_SQL)
    counts: dict[str, int] = {}
    for table, expected in EXPECTED_TABLE_COUNTS.items():
        actual = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if actual != expected:
            raise AssertionError(f"Seed mismatch on {table}: expected {expected}, got {actual}")
        counts[table] = actual
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed Analytical SQL Workbook datasets into DuckDB.")
    parser.add_argument("--db", default=":memory:", help="Path to DuckDB database file (default: :memory:)")
    args = parser.parse_args()

    con = duckdb.connect(args.db)
    counts = seed_all(con)
    for table, count in counts.items():
        print(f"  [OK] {table:<20} -> {count:>3} rows")
    con.close()


if __name__ == "__main__":
    main()
