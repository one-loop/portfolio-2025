import About from '../../src/views/About';

export const metadata = {
  title: 'About',
  description: 'Learn about Saad Sifar\'s background, education in Computer Science at NYU Abu Dhabi, research in artificial intelligence, and software engineering experience.',
  alternates: {
    canonical: 'https://saadsifar.com/about',
  },
  openGraph: {
    title: 'About | Saad Sifar',
    description: 'Learn about Saad Sifar\'s background, education in Computer Science at NYU Abu Dhabi, research in artificial intelligence, and software engineering experience.',
    url: 'https://saadsifar.com/about',
    type: 'profile',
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
    title: 'About | Saad Sifar',
    description: 'Learn about Saad Sifar\'s background, education in Computer Science at NYU Abu Dhabi, research in artificial intelligence, and software engineering experience.',
    images: ['/images/preview.jpg'],
  },
};

export default function Page() {
  return <About />;
}
