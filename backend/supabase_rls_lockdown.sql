-- Home Mandi: Supabase Row Level Security lockdown
--
-- This backend talks to Postgres directly over DATABASE_URL (a normal Postgres
-- role), never through Supabase's auto-generated PostgREST API. That REST API
-- is still live on this project by default and will serve rows from any table
-- without RLS enabled to anyone holding the project's anon/public API key
-- (visible in the project's API settings), regardless of whether the app
-- itself ever uses that key.
--
-- Enabling RLS with zero policies below makes every one of these tables
-- unreadable and unwritable through the PostgREST/anon and authenticated
-- roles, while leaving this app's direct Postgres connection (which bypasses
-- PostgREST and RLS entirely as the owning role) fully unaffected.
--
-- Run this once in the Supabase SQL Editor (Project -> SQL Editor -> New query).
-- Safe to re-run: ENABLE ROW LEVEL SECURITY is idempotent.

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE addresses ENABLE ROW LEVEL SECURITY;
ALTER TABLE restaurants ENABLE ROW LEVEL SECURITY;
ALTER TABLE menu_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE menu_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE menu_price_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE coupons ENABLE ROW LEVEL SECURITY;
ALTER TABLE coupon_usages ENABLE ROW LEVEL SECURITY;
ALTER TABLE restaurant_offers ENABLE ROW LEVEL SECURITY;
ALTER TABLE restaurant_reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE container_types ENABLE ROW LEVEL SECURITY;
ALTER TABLE issued_containers ENABLE ROW LEVEL SECURITY;
ALTER TABLE return_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE refunds ENABLE ROW LEVEL SECURITY;
ALTER TABLE loyalty_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE loyalty_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE support_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_audit_logs ENABLE ROW LEVEL SECURITY;

-- No policies are created on purpose: with RLS enabled and no policy, the
-- anon/authenticated roles get zero rows and zero writes through PostgREST.
-- This app's own Postgres connection (DATABASE_URL) is unaffected, since it
-- connects as the table owner / a role RLS does not restrict by default
-- (Supabase's "postgres" role bypasses RLS).
