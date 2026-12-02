import Library from '@/components/Library';
import { profile, videos } from '@/lib/videos';

export default function Home() {
  return <Library videos={videos} profile={profile} />;
}
