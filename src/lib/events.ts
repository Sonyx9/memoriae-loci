/**
 * Nadcházející akce pro homepage.
 *
 * Jak přidat akci: zkopíruj vzorový objekt, vyplň start/end (čas s +01:00 v zimě, +02:00 v létě)
 * a pushni. Akce se na homepage ukazuje do svého konce – pak se v prohlížeči sama skryje,
 * i když se web znovu nebuildí. Když žádná budoucí akce není, celý blok zmizí.
 */
export interface UpcomingEvent {
  title: string;
  /** ISO 8601 s časovou zónou, např. '2026-02-26T17:00:00+01:00' */
  start: string;
  end: string;
  /** 'doporucujeme' = cizí akce, kterou jen doporučujeme; 'poradame' = naše / spolupořádaná */
  type: 'doporucujeme' | 'poradame';
  description: string;
  location?: string;
  image: string;
  imageAlt: string;
  moreUrl?: string;
  moreLabel?: string;
}

export const upcomingEvents: UpcomingEvent[] = [
  // Vzor (už proběhla, proto se nezobrazuje):
  {
    title: 'Hejnice v roce 1938',
    start: '2026-02-26T17:00:00+01:00',
    end: '2026-02-26T18:30:00+01:00',
    type: 'doporucujeme',
    description: 'Přednáška z cyklu Památky kolem nás. Pořádá NPÚ a Krajská vědecká knihovna v Liberci. Přednáší Mgr. Milan Votava a PhDr. Ivan Fuksa. Místo: KVKLI, Velký sál, 2. patro. Vstupné dobrovolné.',
    location: 'KVKLI, Liberec',
    image: '/images/hejnice-1938.webp',
    imageAlt: 'Hejnice v roce 1938',
    moreUrl: 'https://www.kvkli.cz/akce/id:104999/hejnice-v-roce-1938',
    moreLabel: 'Více informací na kvkli.cz →',
  },
];

/** Akce, které při buildu ještě neskončily, seřazené od nejbližší */
export function getUpcomingEvents(now = new Date()): UpcomingEvent[] {
  return upcomingEvents
    .filter((e) => new Date(e.end).getTime() >= now.getTime())
    .sort((a, b) => new Date(a.start).getTime() - new Date(b.start).getTime());
}

export function formatEventDate(iso: string): string {
  return new Date(iso).toLocaleString('cs-CZ', {
    day: 'numeric', month: 'long', year: 'numeric',
    hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Prague',
  }).replace(' v ', ', ');
}

/** Odkaz „Přidat do Google kalendáře“ */
export function googleCalendarUrl(e: UpcomingEvent): string {
  const fmt = (iso: string) => new Date(iso).toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');
  const params = new URLSearchParams({
    action: 'TEMPLATE',
    text: e.title,
    dates: `${fmt(e.start)}/${fmt(e.end)}`,
    details: e.description,
    ...(e.location ? { location: e.location } : {}),
  });
  return `https://www.google.com/calendar/render?${params.toString()}`;
}
