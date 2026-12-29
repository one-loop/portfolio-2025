import Adventrip from '../../../src/views/Adventrip';

const title = 'AdvenTrip';
const description =
  'AdvenTrip, a social travel app built at CalHacks in San Francisco: a swipe feed that learns what trips you like, group trip planning with invite links, and the story of the weekend it was built.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/adventrip',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/adventrip',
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
  return <Adventrip />;
}
