/** Static export: the whole library is plain files, so Netlify (or any static host) can serve it. */
const nextConfig = { output: 'export', trailingSlash: true, images: { unoptimized: true } };
export default nextConfig;
