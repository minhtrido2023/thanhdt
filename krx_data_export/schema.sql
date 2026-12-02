--
-- PostgreSQL database dump
--

\restrict IdMaOFXgMh6imOyx6YkKxLA750YNLRJr4EHeTSkEAY0U6kJdzfwJeJOZuln0jf9

-- Dumped from database version 14.23 (Ubuntu 14.23-1.pgdg22.04+1)
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: ticks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ticks (
    symbol character varying(20) NOT NULL,
    "time" timestamp with time zone NOT NULL,
    match_qtty integer,
    match_price double precision,
    side integer,
    session integer,
    received_time timestamp with time zone,
    floor_code integer
);


--
-- Name: krx_mdds_v2_ticks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.krx_mdds_v2_ticks (
    market_id integer,
    board_id integer,
    isin text,
    symbol text,
    match_price double precision,
    match_qtty double precision,
    sending_time timestamp with time zone NOT NULL,
    board_id_original integer,
    trading_session_id integer,
    total_volume_traded bigint,
    gross_trade_amount double precision,
    side integer,
    created_date timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.krx_mdds_v2_derivative_stock_ohlc (
    "time" timestamp with time zone NOT NULL,
    "timestamp" bigint,
    open double precision,
    high double precision,
    low double precision,
    close double precision,
    volume bigint,
    symbol text,
    resolution text,
    last_updated bigint
);


--
-- Name: krx_mdds_v2_stock_ohlc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.krx_mdds_v2_stock_ohlc (
    "time" timestamp with time zone NOT NULL,
    "timestamp" bigint,
    open double precision,
    high double precision,
    low double precision,
    close double precision,
    volume bigint,
    symbol text,
    resolution text,
    last_updated bigint
);


--
-- Name: krx_mdds_v2_top_prices; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.krx_mdds_v2_top_prices (
    market_id integer,
    board_id integer,
    isin text,
    symbol text,
    sending_time timestamp with time zone,
    bid jsonb,
    offer jsonb,
    total_offer_qtty double precision,
    total_bid_qtty double precision,
    board_id_original integer,
    symbol_type text,
    created_date timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: index_ohlc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.index_ohlc (
    "time" timestamp without time zone NOT NULL,
    "timestamp" integer,
    symbol character varying(20),
    open double precision,
    high double precision,
    low double precision,
    close double precision,
    volume double precision,
    resolution character varying(20),
    last_updated integer
);


--
-- Name: top_prices; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.top_prices (
    "time" timestamp with time zone NOT NULL,
    symbol text NOT NULL,
    bid jsonb,
    ask jsonb,
    total_offer_qtty double precision,
    total_bid_qtty double precision,
    received_time timestamp with time zone,
    floor_code integer
);


--
-- Name: index_ohlc index_ohlc_unique_constraint; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.index_ohlc
    ADD CONSTRAINT index_ohlc_unique_constraint UNIQUE ("time", symbol, resolution);


--
-- Name: ticks ticks_pkey1; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ticks
    ADD CONSTRAINT ticks_pkey1 PRIMARY KEY (symbol, "time");


--
-- Name: top_prices top_prices_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.top_prices
    ADD CONSTRAINT top_prices_pkey PRIMARY KEY (symbol);


--
-- Name: index_ohlc_symbol_resolution_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX index_ohlc_symbol_resolution_time_idx ON public.index_ohlc USING btree (symbol, resolution, "time" DESC);


--
-- Name: index_ohlc_symbol_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX index_ohlc_symbol_time_idx ON public.index_ohlc USING btree (symbol, "time" DESC);


--
-- Name: index_ohlc_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX index_ohlc_time_idx ON public.index_ohlc USING btree ("time" DESC);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc_symbol_resolution_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_derivative_stock_ohlc_symbol_resolution_time_idx ON public.krx_mdds_v2_derivative_stock_ohlc USING btree (symbol, resolution, "time" DESC);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc_symbol_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_derivative_stock_ohlc_symbol_time_idx ON public.krx_mdds_v2_derivative_stock_ohlc USING btree (symbol, "time" DESC);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_derivative_stock_ohlc_time_idx ON public.krx_mdds_v2_derivative_stock_ohlc USING btree ("time" DESC);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc_time_resolution; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_derivative_stock_ohlc_time_resolution ON public.krx_mdds_v2_derivative_stock_ohlc USING btree ("time", resolution);


--
-- Name: krx_mdds_v2_derivative_stock_ohlc_unique_constraint; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX krx_mdds_v2_derivative_stock_ohlc_unique_constraint ON public.krx_mdds_v2_derivative_stock_ohlc USING btree ("time", symbol, resolution);


--
-- Name: krx_mdds_v2_stock_ohlc_symbol_resolution_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_stock_ohlc_symbol_resolution_time_idx ON public.krx_mdds_v2_stock_ohlc USING btree (symbol, resolution, "time" DESC);


--
-- Name: krx_mdds_v2_stock_ohlc_symbol_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_stock_ohlc_symbol_time_idx ON public.krx_mdds_v2_stock_ohlc USING btree (symbol, "time" DESC);


--
-- Name: krx_mdds_v2_stock_ohlc_time_resolution; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_stock_ohlc_time_resolution ON public.krx_mdds_v2_stock_ohlc USING btree ("time", resolution);


--
-- Name: krx_mdds_v2_stock_ohlc_unique_constraint; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX krx_mdds_v2_stock_ohlc_unique_constraint ON public.krx_mdds_v2_stock_ohlc USING btree ("time", symbol, resolution);


--
-- Name: krx_mdds_v2_ticks_created_date_index; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_ticks_created_date_index ON public.krx_mdds_v2_ticks USING btree (created_date);


--
-- Name: krx_mdds_v2_ticks_sending_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_ticks_sending_time_idx ON public.krx_mdds_v2_ticks USING btree (sending_time DESC);


--
-- Name: krx_mdds_v2_ticks_symbol_sending_time_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_ticks_symbol_sending_time_idx ON public.krx_mdds_v2_ticks USING btree (symbol, sending_time DESC);


--
-- Name: krx_mdds_v2_top_prices_created_date_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX krx_mdds_v2_top_prices_created_date_idx ON public.krx_mdds_v2_top_prices USING btree (created_date DESC);


--
-- Name: ticks_time_idx1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ticks_time_idx1 ON public.ticks USING btree ("time" DESC);


--
-- Name: krx_mdds_v2_ticks ts_cagg_invalidation_trigger; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_cagg_invalidation_trigger AFTER INSERT OR DELETE OR UPDATE ON public.krx_mdds_v2_ticks FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.continuous_agg_invalidation_trigger('174');


--
-- Name: ticks ts_cagg_invalidation_trigger; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_cagg_invalidation_trigger AFTER INSERT OR DELETE OR UPDATE ON public.ticks FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.continuous_agg_invalidation_trigger('39');


--
-- Name: index_ohlc ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.index_ohlc FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- Name: krx_mdds_v2_derivative_stock_ohlc ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.krx_mdds_v2_derivative_stock_ohlc FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- Name: krx_mdds_v2_stock_ohlc ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.krx_mdds_v2_stock_ohlc FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- Name: krx_mdds_v2_ticks ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.krx_mdds_v2_ticks FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- Name: krx_mdds_v2_top_prices ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.krx_mdds_v2_top_prices FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- Name: ticks ts_insert_blocker; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ts_insert_blocker BEFORE INSERT ON public.ticks FOR EACH ROW EXECUTE FUNCTION _timescaledb_functions.insert_blocker();


--
-- PostgreSQL database dump complete
--

\unrestrict IdMaOFXgMh6imOyx6YkKxLA750YNLRJr4EHeTSkEAY0U6kJdzfwJeJOZuln0jf9

