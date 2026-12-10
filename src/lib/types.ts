import type { CollectionEntry } from 'astro:content';

export interface Article {
  id: string;
  title: string;
  slug: string;
  date: string;
  publishedAt: string;
  updatedAt?: string;
  status: 'draft' | 'published';
  excerpt: string;
  content: string;
  cover?: { src: string; alt: string };
  coverImage?: string;
  heroCaption?: string;
  gallery?: Array<{ src: string; alt: string }>;
  project?: string;
  tags: string[];
  author?: string;
  sources?: string[];
  entry?: CollectionEntry<'articles'>;
}

export interface Project {
  slug: string;
  name: string;
  description: string;
  heroImage: string;
  heroImageAlt?: string;
  heroImageTitle?: string;
  heroImageDescription?: string;
  /** Pozice ořezu obrázku (např. "50% 0%" = horní část, aby byl vidět obličej) */
  heroImagePosition?: string;
  longDescription?: string;
  externalUrl?: string;
  subtitle?: string;
  /** Podtitul jen v menu Projekty (když se má lišit od karty na úvodu) */
  menuSubtitle?: string;
}
