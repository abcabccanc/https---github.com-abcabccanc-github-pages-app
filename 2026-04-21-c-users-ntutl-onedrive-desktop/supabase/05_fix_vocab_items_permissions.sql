grant usage on schema public to authenticated;
grant select, insert, update, delete on public.vocab_items to authenticated;
grant usage, select on sequence public.vocab_items_id_seq to authenticated;
