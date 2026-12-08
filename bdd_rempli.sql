--
-- PostgreSQL database dump
--

\restrict Rj1IvoNAy7v2tb6zC0xfFTaZ0ggvCAGgI1BJZ3IuB1p96BS5JZfZBFmaQHdT3ks

-- Dumped from database version 18.3
-- Dumped by pg_dump version 18.3

-- Started on 2026-12-08 10:30:04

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
-- TOC entry 231 (class 1259 OID 41624)
-- Name: disponibilite; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.disponibilite (
    id_dispo integer NOT NULL,
    type_ressource character varying(20) NOT NULL,
    id_ressource integer NOT NULL,
    debut timestamp without time zone NOT NULL,
    fin timestamp without time zone NOT NULL,
    CONSTRAINT disponibilite_check CHECK ((fin > debut)),
    CONSTRAINT disponibilite_type_ressource_check CHECK (((type_ressource)::text = ANY ((ARRAY['PATIENT'::character varying, 'PRATICIEN'::character varying, 'SALLE'::character varying, 'EQUIPEMENT'::character varying])::text[])))
);


ALTER TABLE public.disponibilite OWNER TO postgres;

--
-- TOC entry 230 (class 1259 OID 41623)
-- Name: disponibilite_id_dispo_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.disponibilite_id_dispo_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.disponibilite_id_dispo_seq OWNER TO postgres;

--
-- TOC entry 5167 (class 0 OID 0)
-- Dependencies: 230
-- Name: disponibilite_id_dispo_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.disponibilite_id_dispo_seq OWNED BY public.disponibilite.id_dispo;


--
-- TOC entry 226 (class 1259 OID 41576)
-- Name: equipement; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.equipement (
    id_equipement integer NOT NULL,
    nom character varying(100) NOT NULL,
    type_equipement character varying(50) NOT NULL,
    quantite_disponible integer DEFAULT 1,
    id_salle_fixe integer,
    CONSTRAINT equipement_quantite_disponible_check CHECK ((quantite_disponible >= 1))
);


ALTER TABLE public.equipement OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 41575)
-- Name: equipement_id_equipement_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.equipement_id_equipement_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.equipement_id_equipement_seq OWNER TO postgres;

--
-- TOC entry 5168 (class 0 OID 0)
-- Dependencies: 225
-- Name: equipement_id_equipement_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.equipement_id_equipement_seq OWNED BY public.equipement.id_equipement;


--
-- TOC entry 235 (class 1259 OID 41654)
-- Name: etape_parcours; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.etape_parcours (
    id_etape integer NOT NULL,
    id_parcours integer NOT NULL,
    id_type_rdv integer NOT NULL,
    ordre integer NOT NULL,
    delai_min_minutes integer DEFAULT 0,
    delai_max_minutes integer,
    meme_praticien_etape_prec boolean DEFAULT false,
    CONSTRAINT etape_parcours_delai_min_minutes_check CHECK ((delai_min_minutes >= 0)),
    CONSTRAINT etape_parcours_ordre_check CHECK ((ordre >= 1))
);


ALTER TABLE public.etape_parcours OWNER TO postgres;

--
-- TOC entry 234 (class 1259 OID 41653)
-- Name: etape_parcours_id_etape_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.etape_parcours_id_etape_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.etape_parcours_id_etape_seq OWNER TO postgres;

--
-- TOC entry 5169 (class 0 OID 0)
-- Dependencies: 234
-- Name: etape_parcours_id_etape_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.etape_parcours_id_etape_seq OWNED BY public.etape_parcours.id_etape;


--
-- TOC entry 233 (class 1259 OID 41638)
-- Name: parcours; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.parcours (
    id_parcours integer NOT NULL,
    id_patient integer NOT NULL,
    libelle character varying(100),
    statut character varying(30) DEFAULT 'A_PLANIFIER'::character varying,
    CONSTRAINT parcours_statut_check CHECK (((statut)::text = ANY ((ARRAY['A_PLANIFIER'::character varying, 'EN_COURS_OPTIMISATION'::character varying, 'PLANIFIE'::character varying, 'EN_COURS'::character varying, 'TERMINE'::character varying, 'ANNULE'::character varying])::text[])))
);


ALTER TABLE public.parcours OWNER TO postgres;

--
-- TOC entry 232 (class 1259 OID 41637)
-- Name: parcours_id_parcours_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.parcours_id_parcours_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.parcours_id_parcours_seq OWNER TO postgres;

--
-- TOC entry 5170 (class 0 OID 0)
-- Dependencies: 232
-- Name: parcours_id_parcours_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.parcours_id_parcours_seq OWNED BY public.parcours.id_parcours;


--
-- TOC entry 220 (class 1259 OID 41538)
-- Name: patient; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.patient (
    id_patient integer NOT NULL,
    code_pseudonyme character varying(50) NOT NULL,
    preferences text,
    prioritaire boolean DEFAULT false
);


ALTER TABLE public.patient OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 41537)
-- Name: patient_id_patient_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.patient_id_patient_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.patient_id_patient_seq OWNER TO postgres;

--
-- TOC entry 5171 (class 0 OID 0)
-- Dependencies: 219
-- Name: patient_id_patient_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.patient_id_patient_seq OWNED BY public.patient.id_patient;


--
-- TOC entry 237 (class 1259 OID 41681)
-- Name: planning; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.planning (
    id_planning integer NOT NULL,
    nom_scenario character varying(100) NOT NULL,
    date_generation timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    statut_solveur character varying(30) NOT NULL,
    valeur_objectif numeric(10,2),
    temps_execution_sec numeric(8,3),
    est_actif boolean DEFAULT false
);


ALTER TABLE public.planning OWNER TO postgres;

--
-- TOC entry 236 (class 1259 OID 41680)
-- Name: planning_id_planning_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.planning_id_planning_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.planning_id_planning_seq OWNER TO postgres;

--
-- TOC entry 5172 (class 0 OID 0)
-- Dependencies: 236
-- Name: planning_id_planning_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.planning_id_planning_seq OWNED BY public.planning.id_planning;


--
-- TOC entry 222 (class 1259 OID 41552)
-- Name: praticien; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.praticien (
    id_praticien integer NOT NULL,
    nom character varying(100) NOT NULL,
    specialite character varying(100) NOT NULL,
    capacite_max_jour integer DEFAULT 8,
    CONSTRAINT praticien_capacite_max_jour_check CHECK ((capacite_max_jour > 0))
);


ALTER TABLE public.praticien OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 41551)
-- Name: praticien_id_praticien_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.praticien_id_praticien_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.praticien_id_praticien_seq OWNER TO postgres;

--
-- TOC entry 5173 (class 0 OID 0)
-- Dependencies: 221
-- Name: praticien_id_praticien_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.praticien_id_praticien_seq OWNED BY public.praticien.id_praticien;


--
-- TOC entry 229 (class 1259 OID 41606)
-- Name: praticien_type_rdv; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.praticien_type_rdv (
    id_praticien integer NOT NULL,
    id_type_rdv integer NOT NULL
);


ALTER TABLE public.praticien_type_rdv OWNER TO postgres;

--
-- TOC entry 239 (class 1259 OID 41692)
-- Name: rendez_vous; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.rendez_vous (
    id_rdv integer NOT NULL,
    id_planning integer NOT NULL,
    id_etape integer NOT NULL,
    id_patient integer NOT NULL,
    id_praticien integer NOT NULL,
    id_salle integer NOT NULL,
    id_equipement integer,
    debut timestamp without time zone NOT NULL,
    fin timestamp without time zone NOT NULL,
    origine character varying(30) DEFAULT 'SOLVEUR'::character varying,
    CONSTRAINT rendez_vous_check CHECK ((fin > debut)),
    CONSTRAINT rendez_vous_origine_check CHECK (((origine)::text = ANY ((ARRAY['SOLVEUR'::character varying, 'DEMANDE_PATIENT'::character varying, 'AJOUT_PRATICIEN'::character varying])::text[])))
);


ALTER TABLE public.rendez_vous OWNER TO postgres;

--
-- TOC entry 238 (class 1259 OID 41691)
-- Name: rendez_vous_id_rdv_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.rendez_vous_id_rdv_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.rendez_vous_id_rdv_seq OWNER TO postgres;

--
-- TOC entry 5174 (class 0 OID 0)
-- Dependencies: 238
-- Name: rendez_vous_id_rdv_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.rendez_vous_id_rdv_seq OWNED BY public.rendez_vous.id_rdv;


--
-- TOC entry 224 (class 1259 OID 41564)
-- Name: salle; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.salle (
    id_salle integer NOT NULL,
    nom character varying(50) NOT NULL,
    type_salle character varying(50) NOT NULL
);


ALTER TABLE public.salle OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 41563)
-- Name: salle_id_salle_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.salle_id_salle_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.salle_id_salle_seq OWNER TO postgres;

--
-- TOC entry 5175 (class 0 OID 0)
-- Dependencies: 223
-- Name: salle_id_salle_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.salle_id_salle_seq OWNED BY public.salle.id_salle;


--
-- TOC entry 228 (class 1259 OID 41593)
-- Name: type_rdv; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.type_rdv (
    id_type_rdv integer NOT NULL,
    libelle character varying(100) NOT NULL,
    duree_minutes integer NOT NULL,
    type_salle_requis character varying(50) NOT NULL,
    type_equipement_requis character varying(50),
    CONSTRAINT type_rdv_duree_minutes_check CHECK ((duree_minutes > 0))
);


ALTER TABLE public.type_rdv OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 41592)
-- Name: type_rdv_id_type_rdv_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.type_rdv_id_type_rdv_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.type_rdv_id_type_rdv_seq OWNER TO postgres;

--
-- TOC entry 5176 (class 0 OID 0)
-- Dependencies: 227
-- Name: type_rdv_id_type_rdv_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.type_rdv_id_type_rdv_seq OWNED BY public.type_rdv.id_type_rdv;


--
-- TOC entry 241 (class 1259 OID 41740)
-- Name: utilisateur; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.utilisateur (
    id_user integer NOT NULL,
    login character varying(50) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(20) NOT NULL,
    id_praticien integer,
    id_patient integer,
    CONSTRAINT utilisateur_check CHECK (((((role)::text = 'ADMIN'::text) AND (id_praticien IS NULL) AND (id_patient IS NULL)) OR (((role)::text = 'PRATICIEN'::text) AND (id_praticien IS NOT NULL) AND (id_patient IS NULL)) OR (((role)::text = 'PATIENT'::text) AND (id_patient IS NOT NULL) AND (id_praticien IS NULL)))),
    CONSTRAINT utilisateur_role_check CHECK (((role)::text = ANY ((ARRAY['ADMIN'::character varying, 'PRATICIEN'::character varying, 'PATIENT'::character varying])::text[])))
);


ALTER TABLE public.utilisateur OWNER TO postgres;

--
-- TOC entry 240 (class 1259 OID 41739)
-- Name: utilisateur_id_user_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.utilisateur_id_user_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.utilisateur_id_user_seq OWNER TO postgres;

--
-- TOC entry 5177 (class 0 OID 0)
-- Dependencies: 240
-- Name: utilisateur_id_user_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.utilisateur_id_user_seq OWNED BY public.utilisateur.id_user;


--
-- TOC entry 4918 (class 2604 OID 41627)
-- Name: disponibilite id_dispo; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.disponibilite ALTER COLUMN id_dispo SET DEFAULT nextval('public.disponibilite_id_dispo_seq'::regclass);


--
-- TOC entry 4915 (class 2604 OID 41579)
-- Name: equipement id_equipement; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.equipement ALTER COLUMN id_equipement SET DEFAULT nextval('public.equipement_id_equipement_seq'::regclass);


--
-- TOC entry 4921 (class 2604 OID 41657)
-- Name: etape_parcours id_etape; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etape_parcours ALTER COLUMN id_etape SET DEFAULT nextval('public.etape_parcours_id_etape_seq'::regclass);


--
-- TOC entry 4919 (class 2604 OID 41641)
-- Name: parcours id_parcours; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.parcours ALTER COLUMN id_parcours SET DEFAULT nextval('public.parcours_id_parcours_seq'::regclass);


--
-- TOC entry 4910 (class 2604 OID 41541)
-- Name: patient id_patient; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.patient ALTER COLUMN id_patient SET DEFAULT nextval('public.patient_id_patient_seq'::regclass);


--
-- TOC entry 4924 (class 2604 OID 41684)
-- Name: planning id_planning; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.planning ALTER COLUMN id_planning SET DEFAULT nextval('public.planning_id_planning_seq'::regclass);


--
-- TOC entry 4912 (class 2604 OID 41555)
-- Name: praticien id_praticien; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.praticien ALTER COLUMN id_praticien SET DEFAULT nextval('public.praticien_id_praticien_seq'::regclass);


--
-- TOC entry 4927 (class 2604 OID 41695)
-- Name: rendez_vous id_rdv; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous ALTER COLUMN id_rdv SET DEFAULT nextval('public.rendez_vous_id_rdv_seq'::regclass);


--
-- TOC entry 4914 (class 2604 OID 41567)
-- Name: salle id_salle; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.salle ALTER COLUMN id_salle SET DEFAULT nextval('public.salle_id_salle_seq'::regclass);


--
-- TOC entry 4917 (class 2604 OID 41596)
-- Name: type_rdv id_type_rdv; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_rdv ALTER COLUMN id_type_rdv SET DEFAULT nextval('public.type_rdv_id_type_rdv_seq'::regclass);


--
-- TOC entry 4929 (class 2604 OID 41743)
-- Name: utilisateur id_user; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.utilisateur ALTER COLUMN id_user SET DEFAULT nextval('public.utilisateur_id_user_seq'::regclass);


--
-- TOC entry 5151 (class 0 OID 41624)
-- Dependencies: 231
-- Data for Name: disponibilite; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.disponibilite (id_dispo, type_ressource, id_ressource, debut, fin) FROM stdin;
1	SALLE	1	2026-12-08 08:00:00	2026-12-08 18:00:00
2	SALLE	2	2026-12-08 08:00:00	2026-12-08 18:00:00
3	SALLE	3	2026-12-08 08:00:00	2026-12-08 18:00:00
4	SALLE	4	2026-12-08 08:00:00	2026-12-08 18:00:00
5	SALLE	5	2026-12-08 08:00:00	2026-12-08 18:00:00
6	SALLE	6	2026-12-08 08:00:00	2026-12-08 18:00:00
7	SALLE	7	2026-12-08 08:00:00	2026-12-08 18:00:00
8	EQUIPEMENT	1	2026-12-08 08:00:00	2026-12-08 18:00:00
9	SALLE	8	2026-12-08 08:00:00	2026-12-08 18:00:00
10	EQUIPEMENT	2	2026-12-08 08:00:00	2026-12-08 18:00:00
11	SALLE	9	2026-12-08 08:00:00	2026-12-08 18:00:00
12	EQUIPEMENT	3	2026-12-08 08:00:00	2026-12-08 18:00:00
13	EQUIPEMENT	4	2026-12-08 08:00:00	2026-12-08 18:00:00
14	EQUIPEMENT	5	2026-12-08 08:00:00	2026-12-08 18:00:00
15	EQUIPEMENT	6	2026-12-08 08:00:00	2026-12-08 18:00:00
16	PRATICIEN	1	2026-12-08 08:00:00	2026-12-08 12:30:00
17	PRATICIEN	1	2026-12-08 13:30:00	2026-12-08 18:00:00
18	PRATICIEN	2	2026-12-08 08:00:00	2026-12-08 12:30:00
19	PRATICIEN	2	2026-12-08 13:30:00	2026-12-08 18:00:00
20	PRATICIEN	3	2026-12-08 08:00:00	2026-12-08 12:30:00
21	PRATICIEN	3	2026-12-08 13:30:00	2026-12-08 18:00:00
22	PRATICIEN	4	2026-12-08 08:00:00	2026-12-08 12:30:00
23	PRATICIEN	4	2026-12-08 13:30:00	2026-12-08 18:00:00
24	PRATICIEN	5	2026-12-08 08:00:00	2026-12-08 12:30:00
25	PRATICIEN	5	2026-12-08 13:30:00	2026-12-08 18:00:00
26	PRATICIEN	6	2026-12-08 08:00:00	2026-12-08 12:30:00
27	PRATICIEN	6	2026-12-08 13:30:00	2026-12-08 18:00:00
28	PRATICIEN	7	2026-12-08 08:00:00	2026-12-08 12:30:00
29	PRATICIEN	7	2026-12-08 13:30:00	2026-12-08 18:00:00
30	PRATICIEN	8	2026-12-08 08:00:00	2026-12-08 12:30:00
31	PRATICIEN	8	2026-12-08 13:30:00	2026-12-08 18:00:00
32	PRATICIEN	9	2026-12-08 08:00:00	2026-12-08 12:30:00
33	PRATICIEN	9	2026-12-08 13:30:00	2026-12-08 18:00:00
34	PRATICIEN	10	2026-12-08 08:00:00	2026-12-08 12:30:00
35	PRATICIEN	10	2026-12-08 13:30:00	2026-12-08 18:00:00
36	PRATICIEN	11	2026-12-08 08:00:00	2026-12-08 12:30:00
37	PRATICIEN	11	2026-12-08 13:30:00	2026-12-08 18:00:00
38	PRATICIEN	12	2026-12-08 08:00:00	2026-12-08 12:30:00
39	PRATICIEN	12	2026-12-08 13:30:00	2026-12-08 18:00:00
40	PATIENT	1	2026-12-08 10:00:00	2026-12-08 18:00:00
41	PATIENT	2	2026-12-08 08:00:00	2026-12-08 18:00:00
42	PATIENT	3	2026-12-08 10:00:00	2026-12-08 18:00:00
43	PATIENT	4	2026-12-08 08:00:00	2026-12-08 18:00:00
44	PATIENT	5	2026-12-08 10:00:00	2026-12-08 18:00:00
45	PATIENT	6	2026-12-08 09:00:00	2026-12-08 18:00:00
46	PATIENT	7	2026-12-08 08:00:00	2026-12-08 18:00:00
47	PATIENT	8	2026-12-08 08:00:00	2026-12-08 18:00:00
48	PATIENT	9	2026-12-08 09:00:00	2026-12-08 18:00:00
49	PATIENT	10	2026-12-08 09:00:00	2026-12-08 18:00:00
50	PATIENT	11	2026-12-08 08:00:00	2026-12-08 18:00:00
51	PATIENT	12	2026-12-08 09:00:00	2026-12-08 18:00:00
52	PATIENT	13	2026-12-08 10:00:00	2026-12-08 18:00:00
53	PATIENT	14	2026-12-08 08:00:00	2026-12-08 18:00:00
54	PATIENT	15	2026-12-08 08:00:00	2026-12-08 18:00:00
55	PATIENT	16	2026-12-08 08:00:00	2026-12-08 18:00:00
56	PATIENT	17	2026-12-08 10:00:00	2026-12-08 18:00:00
57	PATIENT	18	2026-12-08 10:00:00	2026-12-08 18:00:00
58	PATIENT	19	2026-12-08 09:00:00	2026-12-08 18:00:00
59	PATIENT	20	2026-12-08 10:00:00	2026-12-08 18:00:00
60	PATIENT	21	2026-12-08 08:00:00	2026-12-08 18:00:00
61	PATIENT	22	2026-12-08 09:00:00	2026-12-08 18:00:00
62	PATIENT	23	2026-12-08 10:00:00	2026-12-08 18:00:00
63	PATIENT	24	2026-12-08 10:00:00	2026-12-08 18:00:00
64	PATIENT	25	2026-12-08 10:00:00	2026-12-08 18:00:00
65	PATIENT	26	2026-12-08 09:00:00	2026-12-08 18:00:00
66	PATIENT	27	2026-12-08 08:00:00	2026-12-08 18:00:00
67	PATIENT	28	2026-12-08 08:00:00	2026-12-08 18:00:00
68	PATIENT	29	2026-12-08 09:00:00	2026-12-08 18:00:00
69	PATIENT	30	2026-12-08 09:00:00	2026-12-08 18:00:00
70	PATIENT	31	2026-12-08 10:00:00	2026-12-08 18:00:00
71	PATIENT	32	2026-12-08 09:00:00	2026-12-08 18:00:00
72	PATIENT	33	2026-12-08 09:00:00	2026-12-08 18:00:00
73	PATIENT	34	2026-12-08 10:00:00	2026-12-08 18:00:00
74	PATIENT	35	2026-12-08 10:00:00	2026-12-08 18:00:00
75	PATIENT	36	2026-12-08 10:00:00	2026-12-08 18:00:00
76	PATIENT	37	2026-12-08 08:00:00	2026-12-08 18:00:00
77	PATIENT	38	2026-12-08 08:00:00	2026-12-08 18:00:00
78	PATIENT	39	2026-12-08 09:00:00	2026-12-08 18:00:00
79	PATIENT	40	2026-12-08 08:00:00	2026-12-08 18:00:00
80	PATIENT	41	2026-12-08 08:00:00	2026-12-08 18:00:00
81	PATIENT	42	2026-12-08 08:00:00	2026-12-08 18:00:00
82	PATIENT	43	2026-12-08 08:00:00	2026-12-08 18:00:00
83	PATIENT	44	2026-12-08 08:00:00	2026-12-08 18:00:00
84	PATIENT	45	2026-12-08 08:00:00	2026-12-08 18:00:00
85	PATIENT	46	2026-12-08 10:00:00	2026-12-08 18:00:00
86	PATIENT	47	2026-12-08 08:00:00	2026-12-08 18:00:00
87	PATIENT	48	2026-12-08 10:00:00	2026-12-08 18:00:00
88	PATIENT	49	2026-12-08 08:00:00	2026-12-08 18:00:00
89	PATIENT	50	2026-12-08 08:00:00	2026-12-08 18:00:00
\.


--
-- TOC entry 5146 (class 0 OID 41576)
-- Dependencies: 226
-- Data for Name: equipement; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.equipement (id_equipement, nom, type_equipement, quantite_disponible, id_salle_fixe) FROM stdin;
1	IRM-Fixe-01	IRM	1	7
2	IRM-Fixe-02	IRM	1	8
3	IRM-Fixe-03	IRM	1	9
4	Echographe-Mobile-01	Echographe	1	\N
5	Echographe-Mobile-02	Echographe	1	\N
6	Echographe-Mobile-03	Echographe	1	\N
\.


--
-- TOC entry 5155 (class 0 OID 41654)
-- Dependencies: 235
-- Data for Name: etape_parcours; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.etape_parcours (id_etape, id_parcours, id_type_rdv, ordre, delai_min_minutes, delai_max_minutes, meme_praticien_etape_prec) FROM stdin;
1	1	1	1	0	\N	f
2	2	1	1	0	\N	f
3	2	3	2	10	60	t
4	2	4	3	10	60	t
5	3	1	1	0	\N	f
6	3	2	2	15	90	f
7	3	4	3	15	90	t
8	4	1	1	0	\N	f
9	4	2	2	15	90	f
10	4	4	3	15	90	t
11	5	1	1	0	\N	f
12	5	3	2	10	60	t
13	5	4	3	10	60	t
14	6	1	1	0	\N	f
15	6	2	2	15	90	f
16	6	4	3	15	90	t
17	7	1	1	0	\N	f
18	7	3	2	10	60	t
19	7	4	3	10	60	t
20	8	2	1	0	\N	f
21	8	4	2	20	120	f
22	9	1	1	0	\N	f
23	10	1	1	0	\N	f
24	10	3	2	10	60	t
25	10	4	3	10	60	t
26	11	2	1	0	\N	f
27	11	4	2	20	120	f
28	12	1	1	0	\N	f
29	12	3	2	10	60	t
30	12	4	3	10	60	t
31	13	1	1	0	\N	f
32	14	1	1	0	\N	f
33	14	3	2	10	60	t
34	14	4	3	10	60	t
35	15	1	1	0	\N	f
36	15	2	2	15	90	f
37	15	4	3	15	90	t
38	16	1	1	0	\N	f
39	16	2	2	15	90	f
40	16	4	3	15	90	t
41	17	2	1	0	\N	f
42	17	4	2	20	120	f
43	18	1	1	0	\N	f
44	19	1	1	0	\N	f
45	19	2	2	15	90	f
46	19	4	3	15	90	t
47	20	1	1	0	\N	f
48	20	2	2	15	90	f
49	20	4	3	15	90	t
50	21	1	1	0	\N	f
51	21	3	2	10	60	t
52	21	4	3	10	60	t
53	22	1	1	0	\N	f
54	23	1	1	0	\N	f
55	24	1	1	0	\N	f
56	24	2	2	15	90	f
57	24	4	3	15	90	t
58	25	1	1	0	\N	f
59	25	2	2	15	90	f
60	25	4	3	15	90	t
61	26	2	1	0	\N	f
62	26	4	2	20	120	f
63	27	1	1	0	\N	f
64	27	2	2	15	90	f
65	27	4	3	15	90	t
66	28	1	1	0	\N	f
67	29	1	1	0	\N	f
68	29	2	2	15	90	f
69	29	4	3	15	90	t
70	30	1	1	0	\N	f
71	30	2	2	15	90	f
72	30	4	3	15	90	t
73	31	1	1	0	\N	f
74	31	3	2	10	60	t
75	31	4	3	10	60	t
76	32	1	1	0	\N	f
77	32	3	2	10	60	t
78	32	4	3	10	60	t
79	33	1	1	0	\N	f
80	34	1	1	0	\N	f
81	35	2	1	0	\N	f
82	35	4	2	20	120	f
83	36	1	1	0	\N	f
84	36	2	2	15	90	f
85	36	4	3	15	90	t
86	37	1	1	0	\N	f
87	37	2	2	15	90	f
88	37	4	3	15	90	t
89	38	1	1	0	\N	f
90	38	2	2	15	90	f
91	38	4	3	15	90	t
92	39	2	1	0	\N	f
93	39	4	2	20	120	f
94	40	1	1	0	\N	f
95	41	1	1	0	\N	f
96	41	3	2	10	60	t
97	41	4	3	10	60	t
98	42	1	1	0	\N	f
99	43	1	1	0	\N	f
100	44	2	1	0	\N	f
101	44	4	2	20	120	f
102	45	1	1	0	\N	f
103	45	3	2	10	60	t
104	45	4	3	10	60	t
105	46	1	1	0	\N	f
106	46	2	2	15	90	f
107	46	4	3	15	90	t
108	47	1	1	0	\N	f
109	48	1	1	0	\N	f
110	48	2	2	15	90	f
111	48	4	3	15	90	t
112	49	1	1	0	\N	f
113	49	3	2	10	60	t
114	49	4	3	10	60	t
115	50	2	1	0	\N	f
116	50	4	2	20	120	f
\.


--
-- TOC entry 5153 (class 0 OID 41638)
-- Dependencies: 233
-- Data for Name: parcours; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.parcours (id_parcours, id_patient, libelle, statut) FROM stdin;
1	1	Parcours consult_simple	A_PLANIFIER
2	2	Parcours complet_cardio	A_PLANIFIER
3	3	Parcours complet_imagerie	A_PLANIFIER
4	4	Parcours complet_imagerie	A_PLANIFIER
5	5	Parcours complet_cardio	A_PLANIFIER
6	6	Parcours complet_imagerie	A_PLANIFIER
7	7	Parcours complet_cardio	A_PLANIFIER
8	8	Parcours imagerie_suivi	A_PLANIFIER
9	9	Parcours consult_simple	A_PLANIFIER
10	10	Parcours complet_cardio	A_PLANIFIER
11	11	Parcours imagerie_suivi	A_PLANIFIER
12	12	Parcours complet_cardio	A_PLANIFIER
13	13	Parcours consult_simple	A_PLANIFIER
14	14	Parcours complet_cardio	A_PLANIFIER
15	15	Parcours complet_imagerie	A_PLANIFIER
16	16	Parcours complet_imagerie	A_PLANIFIER
17	17	Parcours imagerie_suivi	A_PLANIFIER
18	18	Parcours consult_simple	A_PLANIFIER
19	19	Parcours complet_imagerie	A_PLANIFIER
20	20	Parcours complet_imagerie	A_PLANIFIER
21	21	Parcours complet_cardio	A_PLANIFIER
22	22	Parcours consult_simple	A_PLANIFIER
23	23	Parcours consult_simple	A_PLANIFIER
24	24	Parcours complet_imagerie	A_PLANIFIER
25	25	Parcours complet_imagerie	A_PLANIFIER
26	26	Parcours imagerie_suivi	A_PLANIFIER
27	27	Parcours complet_imagerie	A_PLANIFIER
28	28	Parcours consult_simple	A_PLANIFIER
29	29	Parcours complet_imagerie	A_PLANIFIER
30	30	Parcours complet_imagerie	A_PLANIFIER
31	31	Parcours complet_cardio	A_PLANIFIER
32	32	Parcours complet_cardio	A_PLANIFIER
33	33	Parcours consult_simple	A_PLANIFIER
34	34	Parcours consult_simple	A_PLANIFIER
35	35	Parcours imagerie_suivi	A_PLANIFIER
36	36	Parcours complet_imagerie	A_PLANIFIER
37	37	Parcours complet_imagerie	A_PLANIFIER
38	38	Parcours complet_imagerie	A_PLANIFIER
39	39	Parcours imagerie_suivi	A_PLANIFIER
40	40	Parcours consult_simple	A_PLANIFIER
41	41	Parcours complet_cardio	A_PLANIFIER
42	42	Parcours consult_simple	A_PLANIFIER
43	43	Parcours consult_simple	A_PLANIFIER
44	44	Parcours imagerie_suivi	A_PLANIFIER
45	45	Parcours complet_cardio	A_PLANIFIER
46	46	Parcours complet_imagerie	A_PLANIFIER
47	47	Parcours consult_simple	A_PLANIFIER
48	48	Parcours complet_imagerie	A_PLANIFIER
49	49	Parcours complet_cardio	A_PLANIFIER
50	50	Parcours imagerie_suivi	A_PLANIFIER
\.


--
-- TOC entry 5140 (class 0 OID 41538)
-- Dependencies: 220
-- Data for Name: patient; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.patient (id_patient, code_pseudonyme, preferences, prioritaire) FROM stdin;
1	PAT-0001	Aucune préférence	f
2	PAT-0002	Enchaînement rapide	f
3	PAT-0003	Aucune préférence	f
4	PAT-0004	Aucune préférence	t
5	PAT-0005	Aucune préférence	t
6	PAT-0006	Aucune préférence	f
7	PAT-0007	Aucune préférence	f
8	PAT-0008	Aucune préférence	f
9	PAT-0009	Aucune préférence	f
10	PAT-0010	Enchaînement rapide	f
11	PAT-0011	Enchaînement rapide	f
12	PAT-0012	Enchaînement rapide	f
13	PAT-0013	Préfère le matin	f
14	PAT-0014	Enchaînement rapide	t
15	PAT-0015	Aucune préférence	f
16	PAT-0016	Préfère le matin	f
17	PAT-0017	Préfère le matin	f
18	PAT-0018	Enchaînement rapide	f
19	PAT-0019	Aucune préférence	f
20	PAT-0020	Enchaînement rapide	f
21	PAT-0021	Aucune préférence	f
22	PAT-0022	Préfère le matin	f
23	PAT-0023	Enchaînement rapide	f
24	PAT-0024	Préfère le matin	f
25	PAT-0025	Aucune préférence	f
26	PAT-0026	Enchaînement rapide	f
27	PAT-0027	Aucune préférence	f
28	PAT-0028	Aucune préférence	t
29	PAT-0029	Enchaînement rapide	f
30	PAT-0030	Enchaînement rapide	f
31	PAT-0031	Aucune préférence	f
32	PAT-0032	Enchaînement rapide	f
33	PAT-0033	Préfère le matin	f
34	PAT-0034	Enchaînement rapide	t
35	PAT-0035	Aucune préférence	f
36	PAT-0036	Préfère le matin	f
37	PAT-0037	Préfère le matin	f
38	PAT-0038	Enchaînement rapide	f
39	PAT-0039	Aucune préférence	f
40	PAT-0040	Préfère le matin	f
41	PAT-0041	Aucune préférence	f
42	PAT-0042	Enchaînement rapide	f
43	PAT-0043	Enchaînement rapide	f
44	PAT-0044	Préfère le matin	f
45	PAT-0045	Enchaînement rapide	f
46	PAT-0046	Enchaînement rapide	f
47	PAT-0047	Préfère le matin	f
48	PAT-0048	Aucune préférence	t
49	PAT-0049	Aucune préférence	f
50	PAT-0050	Aucune préférence	t
\.


--
-- TOC entry 5157 (class 0 OID 41681)
-- Dependencies: 237
-- Data for Name: planning; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.planning (id_planning, nom_scenario, date_generation, statut_solveur, valeur_objectif, temps_execution_sec, est_actif) FROM stdin;
1	Planning Initial	2026-12-08 10:21:16.063955	ACTIF	\N	\N	t
\.


--
-- TOC entry 5142 (class 0 OID 41552)
-- Dependencies: 222
-- Data for Name: praticien; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.praticien (id_praticien, nom, specialite, capacite_max_jour) FROM stdin;
1	Dr. Praticien-01	Médecine Générale	12
2	Dr. Praticien-02	Radiologie	12
3	Dr. Praticien-03	Cardiologie	12
4	Dr. Praticien-04	Médecine Générale	12
5	Dr. Praticien-05	Radiologie	12
6	Dr. Praticien-06	Cardiologie	12
7	Dr. Praticien-07	Médecine Générale	12
8	Dr. Praticien-08	Radiologie	12
9	Dr. Praticien-09	Cardiologie	12
10	Dr. Praticien-10	Médecine Générale	12
11	Dr. Praticien-11	Radiologie	12
12	Dr. Praticien-12	Cardiologie	12
\.


--
-- TOC entry 5149 (class 0 OID 41606)
-- Dependencies: 229
-- Data for Name: praticien_type_rdv; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.praticien_type_rdv (id_praticien, id_type_rdv) FROM stdin;
1	1
1	4
2	2
3	1
3	3
3	4
4	1
4	4
5	2
6	1
6	3
6	4
7	1
7	4
8	2
9	1
9	3
9	4
10	1
10	4
11	2
12	1
12	3
12	4
\.


--
-- TOC entry 5159 (class 0 OID 41692)
-- Dependencies: 239
-- Data for Name: rendez_vous; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.rendez_vous (id_rdv, id_planning, id_etape, id_patient, id_praticien, id_salle, id_equipement, debut, fin, origine) FROM stdin;
\.


--
-- TOC entry 5144 (class 0 OID 41564)
-- Dependencies: 224
-- Data for Name: salle; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.salle (id_salle, nom, type_salle) FROM stdin;
1	Salle-Consult-01	Consultation
2	Salle-Consult-02	Consultation
3	Salle-Consult-03	Consultation
4	Salle-Consult-04	Consultation
5	Salle-Consult-05	Consultation
6	Salle-Consult-06	Consultation
7	Salle-Imagerie-01	Imagerie
8	Salle-Imagerie-02	Imagerie
9	Salle-Imagerie-03	Imagerie
\.


--
-- TOC entry 5148 (class 0 OID 41593)
-- Dependencies: 228
-- Data for Name: type_rdv; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.type_rdv (id_type_rdv, libelle, duree_minutes, type_salle_requis, type_equipement_requis) FROM stdin;
1	Consultation initiale	30	Consultation	\N
2	Imagerie IRM	45	Imagerie	IRM
3	Échographie cardiaque	30	Consultation	Echographe
4	Consultation de suivi	20	Consultation	\N
\.


--
-- TOC entry 5161 (class 0 OID 41740)
-- Dependencies: 241
-- Data for Name: utilisateur; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.utilisateur (id_user, login, password_hash, role, id_praticien, id_patient) FROM stdin;
1	admin	hash_admin_123	ADMIN	\N	\N
2	prat01	hash_prat_01	PRATICIEN	1	\N
3	prat02	hash_prat_02	PRATICIEN	2	\N
4	prat03	hash_prat_03	PRATICIEN	3	\N
5	prat04	hash_prat_04	PRATICIEN	4	\N
6	prat05	hash_prat_05	PRATICIEN	5	\N
7	prat06	hash_prat_06	PRATICIEN	6	\N
8	prat07	hash_prat_07	PRATICIEN	7	\N
9	prat08	hash_prat_08	PRATICIEN	8	\N
10	prat09	hash_prat_09	PRATICIEN	9	\N
11	prat10	hash_prat_10	PRATICIEN	10	\N
12	prat11	hash_prat_11	PRATICIEN	11	\N
13	prat12	hash_prat_12	PRATICIEN	12	\N
14	pat0001	hash_pat_0001	PATIENT	\N	1
15	pat0002	hash_pat_0002	PATIENT	\N	2
16	pat0003	hash_pat_0003	PATIENT	\N	3
17	pat0004	hash_pat_0004	PATIENT	\N	4
18	pat0005	hash_pat_0005	PATIENT	\N	5
19	pat0006	hash_pat_0006	PATIENT	\N	6
20	pat0007	hash_pat_0007	PATIENT	\N	7
21	pat0008	hash_pat_0008	PATIENT	\N	8
22	pat0009	hash_pat_0009	PATIENT	\N	9
23	pat0010	hash_pat_0010	PATIENT	\N	10
24	pat0011	hash_pat_0011	PATIENT	\N	11
25	pat0012	hash_pat_0012	PATIENT	\N	12
26	pat0013	hash_pat_0013	PATIENT	\N	13
27	pat0014	hash_pat_0014	PATIENT	\N	14
28	pat0015	hash_pat_0015	PATIENT	\N	15
29	pat0016	hash_pat_0016	PATIENT	\N	16
30	pat0017	hash_pat_0017	PATIENT	\N	17
31	pat0018	hash_pat_0018	PATIENT	\N	18
32	pat0019	hash_pat_0019	PATIENT	\N	19
33	pat0020	hash_pat_0020	PATIENT	\N	20
34	pat0021	hash_pat_0021	PATIENT	\N	21
35	pat0022	hash_pat_0022	PATIENT	\N	22
36	pat0023	hash_pat_0023	PATIENT	\N	23
37	pat0024	hash_pat_0024	PATIENT	\N	24
38	pat0025	hash_pat_0025	PATIENT	\N	25
39	pat0026	hash_pat_0026	PATIENT	\N	26
40	pat0027	hash_pat_0027	PATIENT	\N	27
41	pat0028	hash_pat_0028	PATIENT	\N	28
42	pat0029	hash_pat_0029	PATIENT	\N	29
43	pat0030	hash_pat_0030	PATIENT	\N	30
44	pat0031	hash_pat_0031	PATIENT	\N	31
45	pat0032	hash_pat_0032	PATIENT	\N	32
46	pat0033	hash_pat_0033	PATIENT	\N	33
47	pat0034	hash_pat_0034	PATIENT	\N	34
48	pat0035	hash_pat_0035	PATIENT	\N	35
49	pat0036	hash_pat_0036	PATIENT	\N	36
50	pat0037	hash_pat_0037	PATIENT	\N	37
51	pat0038	hash_pat_0038	PATIENT	\N	38
52	pat0039	hash_pat_0039	PATIENT	\N	39
53	pat0040	hash_pat_0040	PATIENT	\N	40
54	pat0041	hash_pat_0041	PATIENT	\N	41
55	pat0042	hash_pat_0042	PATIENT	\N	42
56	pat0043	hash_pat_0043	PATIENT	\N	43
57	pat0044	hash_pat_0044	PATIENT	\N	44
58	pat0045	hash_pat_0045	PATIENT	\N	45
59	pat0046	hash_pat_0046	PATIENT	\N	46
60	pat0047	hash_pat_0047	PATIENT	\N	47
61	pat0048	hash_pat_0048	PATIENT	\N	48
62	pat0049	hash_pat_0049	PATIENT	\N	49
63	pat0050	hash_pat_0050	PATIENT	\N	50
\.


--
-- TOC entry 5178 (class 0 OID 0)
-- Dependencies: 230
-- Name: disponibilite_id_dispo_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.disponibilite_id_dispo_seq', 89, true);


--
-- TOC entry 5179 (class 0 OID 0)
-- Dependencies: 225
-- Name: equipement_id_equipement_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.equipement_id_equipement_seq', 6, true);


--
-- TOC entry 5180 (class 0 OID 0)
-- Dependencies: 234
-- Name: etape_parcours_id_etape_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.etape_parcours_id_etape_seq', 116, true);


--
-- TOC entry 5181 (class 0 OID 0)
-- Dependencies: 232
-- Name: parcours_id_parcours_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.parcours_id_parcours_seq', 50, true);


--
-- TOC entry 5182 (class 0 OID 0)
-- Dependencies: 219
-- Name: patient_id_patient_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.patient_id_patient_seq', 50, true);


--
-- TOC entry 5183 (class 0 OID 0)
-- Dependencies: 236
-- Name: planning_id_planning_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.planning_id_planning_seq', 1, true);


--
-- TOC entry 5184 (class 0 OID 0)
-- Dependencies: 221
-- Name: praticien_id_praticien_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.praticien_id_praticien_seq', 12, true);


--
-- TOC entry 5185 (class 0 OID 0)
-- Dependencies: 238
-- Name: rendez_vous_id_rdv_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.rendez_vous_id_rdv_seq', 1, false);


--
-- TOC entry 5186 (class 0 OID 0)
-- Dependencies: 223
-- Name: salle_id_salle_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.salle_id_salle_seq', 9, true);


--
-- TOC entry 5187 (class 0 OID 0)
-- Dependencies: 227
-- Name: type_rdv_id_type_rdv_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.type_rdv_id_type_rdv_seq', 4, true);


--
-- TOC entry 5188 (class 0 OID 0)
-- Dependencies: 240
-- Name: utilisateur_id_user_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.utilisateur_id_user_seq', 63, true);


--
-- TOC entry 4961 (class 2606 OID 41636)
-- Name: disponibilite disponibilite_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.disponibilite
    ADD CONSTRAINT disponibilite_pkey PRIMARY KEY (id_dispo);


--
-- TOC entry 4953 (class 2606 OID 41586)
-- Name: equipement equipement_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.equipement
    ADD CONSTRAINT equipement_pkey PRIMARY KEY (id_equipement);


--
-- TOC entry 4965 (class 2606 OID 41669)
-- Name: etape_parcours etape_parcours_id_parcours_ordre_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etape_parcours
    ADD CONSTRAINT etape_parcours_id_parcours_ordre_key UNIQUE (id_parcours, ordre);


--
-- TOC entry 4967 (class 2606 OID 41667)
-- Name: etape_parcours etape_parcours_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etape_parcours
    ADD CONSTRAINT etape_parcours_pkey PRIMARY KEY (id_etape);


--
-- TOC entry 4963 (class 2606 OID 41647)
-- Name: parcours parcours_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.parcours
    ADD CONSTRAINT parcours_pkey PRIMARY KEY (id_parcours);


--
-- TOC entry 4943 (class 2606 OID 41550)
-- Name: patient patient_code_pseudonyme_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.patient
    ADD CONSTRAINT patient_code_pseudonyme_key UNIQUE (code_pseudonyme);


--
-- TOC entry 4945 (class 2606 OID 41548)
-- Name: patient patient_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.patient
    ADD CONSTRAINT patient_pkey PRIMARY KEY (id_patient);


--
-- TOC entry 4969 (class 2606 OID 41690)
-- Name: planning planning_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.planning
    ADD CONSTRAINT planning_pkey PRIMARY KEY (id_planning);


--
-- TOC entry 4947 (class 2606 OID 41562)
-- Name: praticien praticien_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.praticien
    ADD CONSTRAINT praticien_pkey PRIMARY KEY (id_praticien);


--
-- TOC entry 4959 (class 2606 OID 41612)
-- Name: praticien_type_rdv praticien_type_rdv_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.praticien_type_rdv
    ADD CONSTRAINT praticien_type_rdv_pkey PRIMARY KEY (id_praticien, id_type_rdv);


--
-- TOC entry 4971 (class 2606 OID 41708)
-- Name: rendez_vous rendez_vous_id_planning_id_etape_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_planning_id_etape_key UNIQUE (id_planning, id_etape);


--
-- TOC entry 4973 (class 2606 OID 41706)
-- Name: rendez_vous rendez_vous_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_pkey PRIMARY KEY (id_rdv);


--
-- TOC entry 4949 (class 2606 OID 41574)
-- Name: salle salle_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.salle
    ADD CONSTRAINT salle_nom_key UNIQUE (nom);


--
-- TOC entry 4951 (class 2606 OID 41572)
-- Name: salle salle_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.salle
    ADD CONSTRAINT salle_pkey PRIMARY KEY (id_salle);


--
-- TOC entry 4955 (class 2606 OID 41605)
-- Name: type_rdv type_rdv_libelle_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_rdv
    ADD CONSTRAINT type_rdv_libelle_key UNIQUE (libelle);


--
-- TOC entry 4957 (class 2606 OID 41603)
-- Name: type_rdv type_rdv_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_rdv
    ADD CONSTRAINT type_rdv_pkey PRIMARY KEY (id_type_rdv);


--
-- TOC entry 4975 (class 2606 OID 41753)
-- Name: utilisateur utilisateur_login_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.utilisateur
    ADD CONSTRAINT utilisateur_login_key UNIQUE (login);


--
-- TOC entry 4977 (class 2606 OID 41751)
-- Name: utilisateur utilisateur_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.utilisateur
    ADD CONSTRAINT utilisateur_pkey PRIMARY KEY (id_user);


--
-- TOC entry 4978 (class 2606 OID 41587)
-- Name: equipement equipement_id_salle_fixe_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.equipement
    ADD CONSTRAINT equipement_id_salle_fixe_fkey FOREIGN KEY (id_salle_fixe) REFERENCES public.salle(id_salle) ON DELETE SET NULL;


--
-- TOC entry 4982 (class 2606 OID 41670)
-- Name: etape_parcours etape_parcours_id_parcours_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etape_parcours
    ADD CONSTRAINT etape_parcours_id_parcours_fkey FOREIGN KEY (id_parcours) REFERENCES public.parcours(id_parcours) ON DELETE CASCADE;


--
-- TOC entry 4983 (class 2606 OID 41675)
-- Name: etape_parcours etape_parcours_id_type_rdv_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etape_parcours
    ADD CONSTRAINT etape_parcours_id_type_rdv_fkey FOREIGN KEY (id_type_rdv) REFERENCES public.type_rdv(id_type_rdv);


--
-- TOC entry 4981 (class 2606 OID 41648)
-- Name: parcours parcours_id_patient_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.parcours
    ADD CONSTRAINT parcours_id_patient_fkey FOREIGN KEY (id_patient) REFERENCES public.patient(id_patient) ON DELETE CASCADE;


--
-- TOC entry 4979 (class 2606 OID 41613)
-- Name: praticien_type_rdv praticien_type_rdv_id_praticien_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.praticien_type_rdv
    ADD CONSTRAINT praticien_type_rdv_id_praticien_fkey FOREIGN KEY (id_praticien) REFERENCES public.praticien(id_praticien) ON DELETE CASCADE;


--
-- TOC entry 4980 (class 2606 OID 41618)
-- Name: praticien_type_rdv praticien_type_rdv_id_type_rdv_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.praticien_type_rdv
    ADD CONSTRAINT praticien_type_rdv_id_type_rdv_fkey FOREIGN KEY (id_type_rdv) REFERENCES public.type_rdv(id_type_rdv) ON DELETE CASCADE;


--
-- TOC entry 4984 (class 2606 OID 41734)
-- Name: rendez_vous rendez_vous_id_equipement_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_equipement_fkey FOREIGN KEY (id_equipement) REFERENCES public.equipement(id_equipement);


--
-- TOC entry 4985 (class 2606 OID 41714)
-- Name: rendez_vous rendez_vous_id_etape_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_etape_fkey FOREIGN KEY (id_etape) REFERENCES public.etape_parcours(id_etape) ON DELETE CASCADE;


--
-- TOC entry 4986 (class 2606 OID 41719)
-- Name: rendez_vous rendez_vous_id_patient_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_patient_fkey FOREIGN KEY (id_patient) REFERENCES public.patient(id_patient);


--
-- TOC entry 4987 (class 2606 OID 41709)
-- Name: rendez_vous rendez_vous_id_planning_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_planning_fkey FOREIGN KEY (id_planning) REFERENCES public.planning(id_planning) ON DELETE CASCADE;


--
-- TOC entry 4988 (class 2606 OID 41724)
-- Name: rendez_vous rendez_vous_id_praticien_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_praticien_fkey FOREIGN KEY (id_praticien) REFERENCES public.praticien(id_praticien);


--
-- TOC entry 4989 (class 2606 OID 41729)
-- Name: rendez_vous rendez_vous_id_salle_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.rendez_vous
    ADD CONSTRAINT rendez_vous_id_salle_fkey FOREIGN KEY (id_salle) REFERENCES public.salle(id_salle);


--
-- TOC entry 4990 (class 2606 OID 41759)
-- Name: utilisateur utilisateur_id_patient_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.utilisateur
    ADD CONSTRAINT utilisateur_id_patient_fkey FOREIGN KEY (id_patient) REFERENCES public.patient(id_patient) ON DELETE SET NULL;


--
-- TOC entry 4991 (class 2606 OID 41754)
-- Name: utilisateur utilisateur_id_praticien_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.utilisateur
    ADD CONSTRAINT utilisateur_id_praticien_fkey FOREIGN KEY (id_praticien) REFERENCES public.praticien(id_praticien) ON DELETE SET NULL;


-- Completed on 2026-12-08 10:30:04

--
-- PostgreSQL database dump complete
--

\unrestrict Rj1IvoNAy7v2tb6zC0xfFTaZ0ggvCAGgI1BJZ3IuB1p96BS5JZfZBFmaQHdT3ks

