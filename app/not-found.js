import NotFound from '../src/views/NotFound';

export const metadata = {
  title: 'Page not found',
  robots: { index: false, follow: true },
};

export default function Page() {
  return <NotFound />;
}
