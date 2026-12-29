import Home from '../src/views/Home';

export const metadata = {
  title: 'Saad Sifar – Portfolio',
  description: 'AI Researcher and Computer Science student at NYU Abu Dhabi building intelligent systems, interactive 3D web graphics, and full-stack software.',
  alternates: {
    canonical: 'https://saadsifar.com',
  },
  openGraph: {
    title: 'Saad Sifar – Portfolio',
    description: 'AI Researcher and Computer Science student at NYU Abu Dhabi building intelligent systems, interactive 3D web graphics, and full-stack software.',
    url: 'https://saadsifar.com',
    type: 'website',
    images: [
      {
        url: '/images/preview.jpg',
        width: 1200,
        height: 630,
        alt: 'Saad Sifar, next to a comic-style 3D drawing of a cozy bedroom at dusk',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Saad Sifar – Portfolio',
    description: 'AI Researcher and Computer Science student at NYU Abu Dhabi building intelligent systems, interactive 3D web graphics, and full-stack software.',
    images: ['/images/preview.jpg'],
  },
};

export default function Page() {
  return <Home />;
}
