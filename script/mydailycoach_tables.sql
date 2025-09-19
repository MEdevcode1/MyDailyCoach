--
-- PostgreSQL database dump
--

\restrict vTVBfEtXyN20dpcbQDbD3erBCx5XWeylT3EUG8DKcyqJKzlGetFUNqfkzAvCsST

-- Dumped from database version 14.19 (Ubuntu 14.19-0ubuntu0.22.04.1)
-- Dumped by pg_dump version 14.19 (Ubuntu 14.19-0ubuntu0.22.04.1)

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: habits; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.habits (
    habit_id integer NOT NULL,
    user_id integer NOT NULL,
    habit_name character varying(100) NOT NULL,
    target_value numeric(10,2) NOT NULL,
    unit character varying(20) NOT NULL,
    start_date date DEFAULT CURRENT_DATE,
    note text,
    is_active boolean DEFAULT true,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT habits_unit_check CHECK (((unit)::text = ANY ((ARRAY['times'::character varying, 'km'::character varying, 'minutes'::character varying, 'hours'::character varying, 'pages'::character varying, 'calories'::character varying, 'steps'::character varying])::text[])))
);


ALTER TABLE public.habits OWNER TO postgres;

--
-- Name: TABLE habits; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON TABLE public.habits IS 'Stores user habits and goals';


--
-- Name: COLUMN habits.target_value; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON COLUMN public.habits.target_value IS 'Target value to achieve for the habit';


--
-- Name: COLUMN habits.unit; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON COLUMN public.habits.unit IS 'Unit of measurement for the habit';


--
-- Name: progress_log; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.progress_log (
    log_id integer NOT NULL,
    user_id integer NOT NULL,
    habit_id integer,
    actual_value numeric(10,2) NOT NULL,
    log_date date DEFAULT CURRENT_DATE,
    note text,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.progress_log OWNER TO postgres;

--
-- Name: TABLE progress_log; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON TABLE public.progress_log IS 'Stores daily progress tracking for habits';


--
-- Name: COLUMN progress_log.actual_value; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON COLUMN public.progress_log.actual_value IS 'Actual value achieved on the log date';


--
-- Name: habits_habit_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.habits_habit_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.habits_habit_id_seq OWNER TO postgres;

--
-- Name: habits_habit_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.habits_habit_id_seq OWNED BY public.habits.habit_id;


--
-- Name: progress_log_log_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.progress_log_log_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.progress_log_log_id_seq OWNER TO postgres;

--
-- Name: progress_log_log_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.progress_log_log_id_seq OWNED BY public.progress_log.log_id;


--
-- Name: tasks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tasks (
    task_id integer NOT NULL,
    user_id integer NOT NULL,
    task_name character varying(200) NOT NULL,
    description text,
    due_date date,
    is_completed boolean DEFAULT false,
    priority character varying(20) DEFAULT 'medium'::character varying,
    habit_id integer,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT tasks_priority_check CHECK (((priority)::text = ANY ((ARRAY['low'::character varying, 'medium'::character varying, 'high'::character varying, 'urgent'::character varying])::text[])))
);


ALTER TABLE public.tasks OWNER TO postgres;

--
-- Name: TABLE tasks; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON TABLE public.tasks IS 'Stores user tasks and to-dos';


--
-- Name: COLUMN tasks.priority; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON COLUMN public.tasks.priority IS 'Task priority level';


--
-- Name: tasks_task_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.tasks_task_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.tasks_task_id_seq OWNER TO postgres;

--
-- Name: tasks_task_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.tasks_task_id_seq OWNED BY public.tasks.task_id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    user_id integer NOT NULL,
    full_name character varying(100) NOT NULL,
    email character varying(255) NOT NULL,
    password_hash character varying(255) NOT NULL,
    account_status character varying(20) DEFAULT 'active'::character varying,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT users_account_status_check CHECK (((account_status)::text = ANY ((ARRAY['active'::character varying, 'suspended'::character varying, 'inactive'::character varying])::text[])))
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: TABLE users; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON TABLE public.users IS 'Stores user account information';


--
-- Name: COLUMN users.password_hash; Type: COMMENT; Schema: public; Owner: postgres
--

COMMENT ON COLUMN public.users.password_hash IS 'Hashed password (never store plain text)';


--
-- Name: users_user_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_user_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.users_user_id_seq OWNER TO postgres;

--
-- Name: users_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_user_id_seq OWNED BY public.users.user_id;


--
-- Name: habits habit_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.habits ALTER COLUMN habit_id SET DEFAULT nextval('public.habits_habit_id_seq'::regclass);


--
-- Name: progress_log log_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.progress_log ALTER COLUMN log_id SET DEFAULT nextval('public.progress_log_log_id_seq'::regclass);


--
-- Name: tasks task_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tasks ALTER COLUMN task_id SET DEFAULT nextval('public.tasks_task_id_seq'::regclass);


--
-- Name: users user_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN user_id SET DEFAULT nextval('public.users_user_id_seq'::regclass);


--
-- Data for Name: habits; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.habits (habit_id, user_id, habit_name, target_value, unit, start_date, note, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: progress_log; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.progress_log (log_id, user_id, habit_id, actual_value, log_date, note, created_at) FROM stdin;
\.


--
-- Data for Name: tasks; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.tasks (task_id, user_id, task_name, description, due_date, is_completed, priority, habit_id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (user_id, full_name, email, password_hash, account_status, created_at, updated_at) FROM stdin;
\.


--
-- Name: habits_habit_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.habits_habit_id_seq', 1, false);


--
-- Name: progress_log_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.progress_log_log_id_seq', 1, false);


--
-- Name: tasks_task_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.tasks_task_id_seq', 1, false);


--
-- Name: users_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_user_id_seq', 1, false);


--
-- Name: habits habits_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.habits
    ADD CONSTRAINT habits_pkey PRIMARY KEY (habit_id);


--
-- Name: progress_log progress_log_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.progress_log
    ADD CONSTRAINT progress_log_pkey PRIMARY KEY (log_id);


--
-- Name: tasks tasks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_pkey PRIMARY KEY (task_id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (user_id);


--
-- Name: idx_habits_active; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_habits_active ON public.habits USING btree (is_active);


--
-- Name: idx_habits_name; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_habits_name ON public.habits USING btree (habit_name);


--
-- Name: idx_habits_start_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_habits_start_date ON public.habits USING btree (start_date);


--
-- Name: idx_habits_user_active; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_habits_user_active ON public.habits USING btree (user_id, is_active);


--
-- Name: idx_habits_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_habits_user_id ON public.habits USING btree (user_id);


--
-- Name: idx_progress_created; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_progress_created ON public.progress_log USING btree (created_at);


--
-- Name: idx_progress_habit_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_progress_habit_id ON public.progress_log USING btree (habit_id);


--
-- Name: idx_progress_log_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_progress_log_date ON public.progress_log USING btree (log_date);


--
-- Name: idx_progress_user_habit_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_progress_user_habit_date ON public.progress_log USING btree (user_id, habit_id, log_date);


--
-- Name: idx_progress_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_progress_user_id ON public.progress_log USING btree (user_id);


--
-- Name: idx_tasks_completed; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_completed ON public.tasks USING btree (is_completed);


--
-- Name: idx_tasks_created; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_created ON public.tasks USING btree (created_at);


--
-- Name: idx_tasks_due_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_due_date ON public.tasks USING btree (due_date);


--
-- Name: idx_tasks_habit_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_habit_id ON public.tasks USING btree (habit_id);


--
-- Name: idx_tasks_priority; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_priority ON public.tasks USING btree (priority);


--
-- Name: idx_tasks_user_completed; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_user_completed ON public.tasks USING btree (user_id, is_completed);


--
-- Name: idx_tasks_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_tasks_user_id ON public.tasks USING btree (user_id);


--
-- Name: idx_users_created; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_users_created ON public.users USING btree (created_at);


--
-- Name: idx_users_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_users_email ON public.users USING btree (email);


--
-- Name: idx_users_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_users_status ON public.users USING btree (account_status);


--
-- Name: habits update_habits_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER update_habits_updated_at BEFORE UPDATE ON public.habits FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: tasks update_tasks_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON public.tasks FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: users update_users_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON public.users FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: habits habits_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.habits
    ADD CONSTRAINT habits_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id) ON DELETE CASCADE;


--
-- Name: progress_log progress_log_habit_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.progress_log
    ADD CONSTRAINT progress_log_habit_id_fkey FOREIGN KEY (habit_id) REFERENCES public.habits(habit_id) ON DELETE CASCADE;


--
-- Name: progress_log progress_log_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.progress_log
    ADD CONSTRAINT progress_log_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id) ON DELETE CASCADE;


--
-- Name: tasks tasks_habit_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_habit_id_fkey FOREIGN KEY (habit_id) REFERENCES public.habits(habit_id) ON DELETE SET NULL;


--
-- Name: tasks tasks_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tasks
    ADD CONSTRAINT tasks_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict vTVBfEtXyN20dpcbQDbD3erBCx5XWeylT3EUG8DKcyqJKzlGetFUNqfkzAvCsST

