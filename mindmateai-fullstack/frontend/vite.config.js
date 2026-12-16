import { defineConfig, loadEnv } from 'vite';
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  const proxy = {
    '/api': {
      target: env.BACKEND_ORIGIN || 'http://127.0.0.1:8000',
      changeOrigin: true,
      rewrite: path => path.replace(/^\/api\b/, ''),
    },
  };
  return { server: { proxy }, preview: { proxy } };
});
