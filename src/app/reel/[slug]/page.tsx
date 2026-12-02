import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { Suspense } from 'react';
import Player from '@/components/Player';
import { pick, profile, videos } from '@/lib/videos';

export function generateStaticParams() {
  return videos.map((v) => ({ slug: v.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const v = videos.find((x) => x.slug === slug);
  if (!v) return {};
  const { data } = pick(v, 'es');
  return { title: `${data.title} · @${profile.handle}`, description: data.caption, openGraph: { images: [data.cover] } };
}

export default async function ReelPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const v = videos.find((x) => x.slug === slug);
  if (!v) notFound();
  return (
    <Suspense>
      <Player video={v} profile={profile} />
    </Suspense>
  );
}
