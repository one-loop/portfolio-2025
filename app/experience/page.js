import Experience from '../../src/views/Experience';

export const metadata = {
  title: 'Experience',
  description: 'Professional software engineering experience, academic research at NYU Abu Dhabi, internship roles, and technical skills of Saad Sifar.',
  alternates: {
    canonical: 'https://saadsifar.com/experience',
  },
  openGraph: {
    title: 'Experience | Saad Sifar',
    description: 'Professional software engineering experience, academic research at NYU Abu Dhabi, internship roles, and technical skills of Saad Sifar.',
    url: 'https://saadsifar.com/experience',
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
    title: 'Experience | Saad Sifar',
    description: 'Professional software engineering experience, academic research at NYU Abu Dhabi, internship roles, and technical skills of Saad Sifar.',
    images: ['/images/preview.jpg'],
  },
};

export default function Page() {
  return <Experience />;
}
