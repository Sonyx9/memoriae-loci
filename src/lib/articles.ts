import type { Article } from './types';
import { getCollection } from 'astro:content';
import type { CollectionEntry } from 'astro:content';
import { toHttps } from './utils';

const FALLBACK_COVER = '/images/liberec-hero.webp';
/** Zástupné cesty ze starých článků, které na webu neexistují */
const MISSING_COVERS = new Set(['/images/placeholder.svg', '/images/liberec.png', '/images/articles/example.jpg']);

/** Titulní obrázek článku; chybějící nebo zástupný nahradí výchozí fotkou. */
function resolveCover(entry: CollectionEntry<'articles'>): string {
  const cover = entry.data.coverImage?.trim() || entry.data.cover?.src;
  return !cover || MISSING_COVERS.has(cover) ? FALLBACK_COVER : toHttps(cover);
}

export function toArticle(entry: CollectionEntry<'articles'>): Article {
  const { data } = entry;
  return {
    id: entry.id,
    title: data.title,
    slug: entry.id.replace(/\.md$/, ''),
    date: data.date || data.publishedAt || '',
    publishedAt: data.publishedAt || data.date || '',
    updatedAt: data.updatedAt,
    status: data.status,
    excerpt: data.excerpt,
    cover: data.cover ? { src: toHttps(data.cover.src), alt: data.cover.alt } : undefined,
    coverImage: resolveCover(entry),
    heroCaption: data.heroCaption,
    gallery: data.gallery?.map((g) => ({ src: toHttps(g.src), alt: g.alt })),
    project: data.project,
    tags: data.tags,
    author: data.author,
    sources: data.sources,
    audioUrl: data.audioUrl,
    youtubeId: data.youtubeId,
    infographic: data.infographic ? { src: toHttps(data.infographic.src), alt: data.infographic.alt } : undefined,
  };
}

/** Publikované články od nejnovějšího */
export async function getPublishedArticles(): Promise<Article[]> {
  const entries = await getCollection('articles', ({ data }) => data.status === 'published');
  return entries
    .map(toArticle)
    .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
}

export async function getArticlesByProject(projectSlug: string): Promise<Article[]> {
  const articles = await getPublishedArticles();
  return articles.filter((a) => a.project === projectSlug);
}

export async function getRelatedArticles(article: Article, limit = 3): Promise<Article[]> {
  const articles = await getPublishedArticles();
  return articles
    .filter((a) => a.id !== article.id && (
      (article.project && a.project === article.project) ||
      article.tags.some((t) => a.tags.includes(t))
    ))
    .slice(0, limit);
}
