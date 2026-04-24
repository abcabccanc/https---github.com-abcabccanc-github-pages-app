alter table public.vocab_items
  alter column next_review type timestamptz
  using case
    when next_review is null then null
    else (next_review::text || ' 00:00:00+08')::timestamptz
  end;

alter table public.vocab_items
  alter column last_reviewed type timestamptz
  using case
    when last_reviewed is null then null
    else (last_reviewed::text || ' 00:00:00+08')::timestamptz
  end;
