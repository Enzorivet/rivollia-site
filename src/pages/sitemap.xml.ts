import { annonces, lien } from '../lib/annonces';
import { site } from '../config';
export const GET = () => {
  const pages = ['/', '/acheter', '/louer', ...(site.afficherInvestir ? ['/investir'] : []), '/love-room', '/groupe', '/contact', ...annonces.map(lien)];
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${pages.map((p) => `<url><loc>${site.url}${p}</loc></url>`).join('')}</urlset>`, { headers: { 'content-type': 'application/xml' } });
};
