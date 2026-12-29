import UnlearningBackdoor from '../../../src/views/UnlearningBackdoor';

const title = 'Unlearning Activated Backdoor Attacks';
const description =
  'A parasitic backdoor that stays dormant inside a model until a privacy deletion request wakes it up. Summer 2026 ML security research by Saad Sifar with Manaar Alam.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/unlearning-backdoor',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/unlearning-backdoor',
    type: 'article',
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
    title: `${title} | Saad Sifar`,
    description,
    images: ['/images/preview.jpg'],
  },
};

export default function Page() {
  return <UnlearningBackdoor />;
}
