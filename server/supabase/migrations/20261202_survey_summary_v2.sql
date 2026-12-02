-- Enhanced Session 2 survey summary RPC (aggregates all Session 2 fields + anonymized free-text).
-- Strictly excludes personal contact fields (contact_name, contact, participant).
-- Run this once in Supabase Dashboard -> SQL Editor to unlock Q5, Q6, Q7, Q9, Major & free-text live in survey_summary/.

create or replace function public.survey_summary_v2(p_session text)
returns jsonb
language sql
security definer
set search_path = public
as $$
  with rows as (
    select
      created_at,
      year,
      useful,
      liked,
      interest,
      change,
      trial,
      comment,
      next_topic,
      -- Parse packed Session 2 metadata from comment:
      -- [Major:CS | WS:5/5(clear) | JP:4/5(easier) | Sathya:5/5] <takeaway>
      nullif((regexp_match(coalesce(comment, ''), '\[Major:([^|\]]+)'))[1], '-') as major,
      ((regexp_match(coalesce(comment, ''), 'WS:([1-5])/5'))[1])::int as ws_sat,
      (regexp_match(coalesce(comment, ''), 'WS:[1-5]/5\(([^)]+)\)'))[1] as ws_img,
      ((regexp_match(coalesce(comment, ''), 'JP:([1-5])/5'))[1])::int as jp_sat,
      (regexp_match(coalesce(comment, ''), 'JP:[1-5]/5\(([^)]+)\)'))[1] as jp_feel,
      ((regexp_match(coalesce(comment, ''), 'Sathya:([1-5])/5'))[1])::int as sathya,
      nullif(trim(regexp_replace(coalesce(comment, ''), '^\[Major:[^\]]*\]\s*', '')), '') as takeaway,
      -- Parse packed Session 2 metadata from next_topic:
      -- [S3:a,b] | [AskSenior:x,y] | SeniorQ:... | <next_q>
      case
        when next_topic ~ '\[S3:([^\]]+)\]'
          then string_to_array((regexp_match(next_topic, '\[S3:([^\]]+)\]'))[1], ',')
        else array[]::text[]
      end as s3_want,
      case
        when next_topic ~ '\[AskSenior:([^\]]+)\]'
          then string_to_array((regexp_match(next_topic, '\[AskSenior:([^\]]+)\]'))[1], ',')
        else array[]::text[]
      end as ask_seniors,
      nullif(trim((regexp_match(coalesce(next_topic, ''), 'SeniorQ:([^|]+)'))[1]), '') as senior_other,
      nullif(trim(regexp_replace(
        regexp_replace(
          regexp_replace(coalesce(next_topic, ''), '\[S3:[^\]]*\]\s*\|?\s*', ''),
          '\[AskSenior:[^\]]*\]\s*\|?\s*', ''
        ),
        'SeniorQ:[^|]*\|?\s*', ''
      )), '') as next_q
    from public.survey_responses
    where session = p_session
  )
  select jsonb_build_object(
    'version', 2,
    'n', (select count(*) from rows),
    'year', (select jsonb_object_agg(k, c) from (select year as k, count(*) as c from rows group by year) t),
    'major', (select jsonb_object_agg(k, c) from (select trim(major) as k, count(*) as c from rows where major is not null group by trim(major)) t),
    'useful', (select jsonb_object_agg(k::text, c) from (select useful as k, count(*) as c from rows group by useful) t),
    'interest', (select jsonb_object_agg(k::text, c) from (select interest as k, count(*) as c from rows group by interest) t),
    'change', (select jsonb_object_agg(k, c) from (select change as k, count(*) as c from rows where change is not null group by change) t),
    'liked', (select jsonb_object_agg(k, c) from (select unnest(liked) as k, count(*) as c from rows group by 1) t),
    'ws_sat', (select jsonb_object_agg(k::text, c) from (select ws_sat as k, count(*) as c from rows where ws_sat is not null group by ws_sat) t),
    'ws_img', (select jsonb_object_agg(k, c) from (select ws_img as k, count(*) as c from rows where ws_img is not null group by ws_img) t),
    'jp_sat', (select jsonb_object_agg(k::text, c) from (select jp_sat as k, count(*) as c from rows where jp_sat is not null group by jp_sat) t),
    'jp_feel', (select jsonb_object_agg(k, c) from (select jp_feel as k, count(*) as c from rows where jp_feel is not null group by jp_feel) t),
    'sathya', (select jsonb_object_agg(k::text, c) from (select sathya as k, count(*) as c from rows where sathya is not null group by sathya) t),
    'ask_seniors', (select jsonb_object_agg(k, c) from (select unnest(ask_seniors) as k, count(*) as c from rows group by 1) t),
    'trial', (select jsonb_object_agg(k, c) from (select trial as k, count(*) as c from rows group by trial) t),
    's3_want', (select jsonb_object_agg(k, c) from (select unnest(s3_want) as k, count(*) as c from rows group by 1) t),
    'takeaways', coalesce((select jsonb_agg(takeaway order by created_at desc) from rows where takeaway is not null), '[]'::jsonb),
    'senior_others', coalesce((select jsonb_agg(senior_other order by created_at desc) from rows where senior_other is not null), '[]'::jsonb),
    'next_qs', coalesce((select jsonb_agg(next_q order by created_at desc) from rows where next_q is not null), '[]'::jsonb)
  );
$$;

grant execute on function public.survey_summary_v2(text) to anon, authenticated;
