import Fieldnotes from '../../../src/views/Fieldnotes';

const title = 'Fieldnotes';
const description =
  'Fieldnotes, an open-source read-it-later app built by a five-person team with the MERN stack for Agile Software Development & DevOps at NYU: status-based reading, highlights and reflections, a mock/MongoDB data layer, and Docker deployment.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/fieldnotes',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/fieldnotes',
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
  return <Fieldnotes />;
}
