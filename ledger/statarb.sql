--
-- PostgreSQL database dump
--

\restrict u6pStTdSonMULXOR63j5lb8opoPMYje6xYxY8XS8IogUqpNbBenyimMZaSUQB0j

-- Dumped from database version 16.16 (Debian 16.16-1.pgdg13+1)
-- Dumped by pg_dump version 16.16 (Debian 16.16-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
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
    assets text,
    weights text,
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
2026-12-16	0	100000	0	0	0
2026-12-17	0	100000	0	0	0
2026-12-18	0	100000	0	0	0
2026-12-21	0	100000	0	0	0
2026-12-22	-5.000000000000001	99995	25000.000000000004	-7325.662148974967	1
2026-12-23	2.8877543119394455	99997.88775431195	24999.325329576994	-7322.774394663029	1
2026-12-24	-20.777792445031622	99977.10996186691	24971.425404995956	-7343.55218710806	1
2026-12-28	1.7812123674746287	99978.89117423439	24969.644192628482	-7341.770974740586	1
2026-12-29	13.058449202251488	99991.94962343664	24907.908026400164	-7328.712525538333	1
2026-12-30	-36.31870052690238	99955.63092290974	24882.273882744215	-7365.031226065235	1
2026-12-31	11.166341854648323	99966.79726476439	24565.767799664776	-7353.864884210589	1
\.


--
-- Data for Name: positions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.positions (spread_id, side, entry_date, entry_z, half_life, assets, weights, shares, last_prices, gross, pnl, days_held) FROM stdin;
TLT/IEF	1	2026-12-22	-2.02209316795037	9.431783888780888	["TLT", "IEF"]	[1.0, -1.8289602938137917]	{"TLT": 110.63056120891875, "IEF": -178.08319407294778}	{"TLT": 77.79000091552734, "IEF": 89.62000274658203}	25000.000000000004	-33.20273523562012	6
\.


--
-- Data for Name: selections; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.selections (id, formed_on, spread_id, grp, assets, weights, method, pvalue, adf_pvalue, half_life, active) FROM stdin;
1	2026-12-14	CVX/COP	oil_majors	["CVX", "COP"]	[1.0, -0.8437267419212624]	engle_granger	0.006574302833348077	0.001308944519052431	6.226372878592571	t
2	2026-12-14	XOM/CVX/COP	oil_majors	["XOM", "CVX", "COP"]	[1.0, -1.6675974851775, 0.7285517848915257]	johansen	0	0.0036085081835130362	6.04510674235131	t
3	2026-12-14	TLT/IEF	treasuries	["TLT", "IEF"]	[1.0, -1.8289602938137917]	engle_granger	0.018323156920827095	0.00423365614529053	9.431783888780888	t
\.


--
-- Data for Name: signals; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.signals (id, date, spread_id, z, action) FROM stdin;
1	2026-12-22	TLT/IEF	-2.02209316795037	BUY_SPREAD
\.


--
-- Data for Name: spread_history; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.spread_history (date, spread_id, value, z) FROM stdin;
2026-12-14	CVX/COP	1.2069965505993565	-0.5128921428637963
2026-12-14	XOM/CVX/COP	-0.27119081310556936	-1.306590529751022
2026-12-14	TLT/IEF	-3.8599110711952873	-0.8577373066746209
2026-12-16	CVX/COP	1.1978405426457668	-1.1295349419127347
2026-12-16	XOM/CVX/COP	-0.2755373505442984	-1.4882438581244015
2026-12-16	TLT/IEF	-3.863672879568365	-1.4603829910310233
2026-12-17	CVX/COP	1.1942479841966769	-1.3564309995441508
2026-12-17	XOM/CVX/COP	-0.2669107368239958	-1.070319319847262
2026-12-17	TLT/IEF	-3.864345940692443	-1.594865075203886
2026-12-18	CVX/COP	1.1955284234144496	-1.215573986494614
2026-12-18	XOM/CVX/COP	-0.25605780704813164	-0.5537908286838711
2026-12-18	TLT/IEF	-3.8629100842565895	-1.3138771305807049
2026-12-21	CVX/COP	1.1974283104331622	-1.037789944490746
2026-12-21	XOM/CVX/COP	-0.26222433170659	-0.8389958165923277
2026-12-21	TLT/IEF	-3.8627700618752474	-1.7152204485601912
2026-12-22	CVX/COP	1.1987211389553991	-0.9317807420467619
2026-12-22	XOM/CVX/COP	-0.2613210811651543	-0.809953680837032
2026-12-22	TLT/IEF	-3.8648274936935376	-2.02209316795037
2026-12-23	CVX/COP	1.1989182914920749	-0.9012288268688609
2026-12-23	XOM/CVX/COP	-0.2590926156383495	-0.7126095299552708
2026-12-23	TLT/IEF	-3.8645007167336	-1.8654804687935835
2026-12-24	CVX/COP	1.199395016549487	-0.8519766210731027
2026-12-24	XOM/CVX/COP	-0.2580962039182553	-0.6639608343695512
2026-12-24	TLT/IEF	-3.866855263776892	-2.1720369978291942
2026-12-28	CVX/COP	1.207287102613062	-0.0996927237693135
2026-12-28	XOM/CVX/COP	-0.270431461611667	-1.2321768421892407
2026-12-28	TLT/IEF	-3.866653626856796	-2.0282069898462813
2026-12-29	CVX/COP	1.204502561397275	-0.34504750828851516
2026-12-29	XOM/CVX/COP	-0.26635336159893885	-1.0310752346130072
2026-12-29	TLT/IEF	-3.8651802591721056	-1.6960737007443
2026-12-30	CVX/COP	1.2022185876147216	-0.5733215987725317
2026-12-30	XOM/CVX/COP	-0.26317821880268477	-0.8662063500936101
2026-12-30	TLT/IEF	-3.8693167907653425	-2.2537934201887646
2026-12-31	CVX/COP	1.2087832021129001	0.24038314148889955
2026-12-31	XOM/CVX/COP	-0.2673602224594167	-1.0371394999208141
2026-12-31	TLT/IEF	-3.868221747402573	-1.9813156416975677
\.


--
-- Data for Name: trades; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.trades (id, date, spread_id, action, reason, z, legs, gross, cost, pnl, days_held) FROM stdin;
1	2026-12-22	TLT/IEF	OPEN_LONG	entry	-2.02209316795037	[{"ticker": "TLT", "shares": 110.63056120891875, "price": 79.87999725341797}, {"ticker": "IEF", "shares": -178.08319407294778, "price": 90.76000213623047}]	25000.000000000004	5.000000000000001	\N	0
\.


--
-- Name: selections_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.selections_id_seq', 3, true);


--
-- Name: signals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.signals_id_seq', 1, true);


--
-- Name: trades_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.trades_id_seq', 1, true);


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

\unrestrict u6pStTdSonMULXOR63j5lb8opoPMYje6xYxY8XS8IogUqpNbBenyimMZaSUQB0j

