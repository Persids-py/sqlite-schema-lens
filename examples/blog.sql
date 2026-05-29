create table authors (
  id integer primary key,
  name text not null,
  email text not null unique
);

create table posts (
  id integer primary key,
  author_id integer not null references authors(id) on delete cascade,
  title text not null,
  body text not null,
  published_at text,
  created_at text not null default current_timestamp
);

create index idx_posts_author_id on posts(author_id);
create index idx_posts_published_at on posts(published_at) where published_at is not null;

create view published_posts as
select posts.id, posts.title, authors.name as author_name, posts.published_at
from posts
join authors on authors.id = posts.author_id
where posts.published_at is not null;

create trigger posts_title_not_empty
before insert on posts
for each row
when length(trim(new.title)) = 0
begin
  select raise(abort, 'post title cannot be empty');
end;

insert into authors (name, email) values
  ('Ada Lovelace', 'ada@example.com'),
  ('Grace Hopper', 'grace@example.com');

insert into posts (author_id, title, body, published_at) values
  (1, 'Notes on analytical engines', 'A short post about computing.', '1843-01-01'),
  (2, 'Debugging systems', 'A short post about compilers.', null);

