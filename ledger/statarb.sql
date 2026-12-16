--
-- PostgreSQL database dump
--

\restrict bm3qDYyrHqvgQPugsJMV3r4bAdwRDN8iNVV66D0IBd05I5jtkFuZF3tFj51zZPZ

-- Dumped from database version 16.16 (Debian 16.16-1.pgdg13+1)
-- Dumped by pg_dump version 18.7 (Ubuntu 18.7-1.pgdg26.04+5)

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

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: -
--

-- *not* creating schema, since initdb creates it


--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON SCHEMA public IS '';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: daily_pnl; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.daily_pnl (
    date date NOT NULL,
    pnl double precision,
    equity double precision,
    gross_exposure double precision,
    net_exposure double precision,
    n_positions integer
);


--
-- Name: positions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.positions (
    spread_id character varying(120) NOT NULL,
    side integer,
    entry_date date,
    entry_z double precision,
    half_life double precision,
    shares text,
    last_prices text,
    gross double precision,
    pnl double precision,
    days_held integer
);


--
-- Name: selections; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.selections (
    id integer NOT NULL,
    formed_on date NOT NULL,
    spread_id character varying(120) NOT NULL,
    grp character varying(40),
    assets text,
    weights text,
    method character varying(20),
    pvalue double precision,
    adf_pvalue double precision,
    half_life double precision,
    active boolean
);


--
-- Name: selections_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.selections_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: selections_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.selections_id_seq OWNED BY public.selections.id;


--
-- Name: signals; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.signals (
    id integer NOT NULL,
    date date,
    spread_id character varying(120),
    z double precision,
    action character varying(20)
);


--
-- Name: signals_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.signals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: signals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.signals_id_seq OWNED BY public.signals.id;


--
-- Name: spread_history; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.spread_history (
    date date NOT NULL,
    spread_id character varying(120) NOT NULL,
    value double precision,
    z double precision
);


--
-- Name: trades; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.trades (
    id integer NOT NULL,
    date date,
    spread_id character varying(120),
    action character varying(20),
    reason character varying(30),
    z double precision,
    legs text,
    gross double precision,
    cost double precision,
    pnl double precision,
    days_held integer
);


--
-- Name: trades_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.trades_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: trades_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.trades_id_seq OWNED BY public.trades.id;


--
-- Name: selections id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.selections ALTER COLUMN id SET DEFAULT nextval('public.selections_id_seq'::regclass);


--
-- Name: signals id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.signals ALTER COLUMN id SET DEFAULT nextval('public.signals_id_seq'::regclass);


--
-- Name: trades id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trades ALTER COLUMN id SET DEFAULT nextval('public.trades_id_seq'::regclass);


--
-- Data for Name: daily_pnl; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.daily_pnl (date, pnl, equity, gross_exposure, net_exposure, n_positions) FROM stdin;
2026-12-14	0	100000	0	0	0
\.


--
-- Data for Name: positions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.positions (spread_id, side, entry_date, entry_z, half_life, shares, last_prices, gross, pnl, days_held) FROM stdin;
\.


--
-- Data for Name: selections; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.selections (id, formed_on, spread_id, grp, assets, weights, method, pvalue, adf_pvalue, half_life, active) FROM stdin;
1	2026-12-14	CVX/COP	oil_majors	["CVX", "COP"]	[1.0, -0.843726736053301]	engle_granger	0.006574321309951244	0.0013089486433340643	6.226377481163389	t
2	2026-12-14	TLT/IEF	treasuries	["TLT", "IEF"]	[1.0, -1.8289610899731368]	engle_granger	0.018324221560605272	0.0042339403366084254	9.431736697548489	t
\.


--
-- Data for Name: signals; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.signals (id, date, spread_id, z, action) FROM stdin;
\.


--
-- Data for Name: spread_history; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.spread_history (date, spread_id, value, z) FROM stdin;
2026-12-14	CVX/COP	1.206996578944377	-0.5128921873011126
2026-12-14	TLT/IEF	-3.8599146715190846	-0.8577374302373835
\.


--
-- Data for Name: trades; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.trades (id, date, spread_id, action, reason, z, legs, gross, cost, pnl, days_held) FROM stdin;
\.


--
-- Name: selections_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.selections_id_seq', 2, true);


--
-- Name: signals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.signals_id_seq', 1, false);


--
-- Name: trades_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.trades_id_seq', 1, false);


--
-- Name: daily_pnl daily_pnl_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.daily_pnl
    ADD CONSTRAINT daily_pnl_pkey PRIMARY KEY (date);


--
-- Name: positions positions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.positions
    ADD CONSTRAINT positions_pkey PRIMARY KEY (spread_id);


--
-- Name: selections selections_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.selections
    ADD CONSTRAINT selections_pkey PRIMARY KEY (id);


--
-- Name: signals signals_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.signals
    ADD CONSTRAINT signals_pkey PRIMARY KEY (id);


--
-- Name: spread_history spread_history_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.spread_history
    ADD CONSTRAINT spread_history_pkey PRIMARY KEY (date, spread_id);


--
-- Name: trades trades_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trades
    ADD CONSTRAINT trades_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict bm3qDYyrHqvgQPugsJMV3r4bAdwRDN8iNVV66D0IBd05I5jtkFuZF3tFj51zZPZ

