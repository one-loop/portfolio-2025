import Portfolio2027 from '../../../src/views/Portfolio2027';

const title = '2027 Portfolio';
const description =
  'How the comic-style 3D bedroom on saadsifar.com went from a 2023 Blender model to the home page, with baked light and a shader that prints every frame like a comic page.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/portfolio-2027',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/portfolio-2027',
    type: 'article',
    images: [
      {
        url: '/projects/portfolio-2027/cover.jpg',
        width: 1600,
        height: 960,
        alt: 'The desk corner of the comic-style 3D bedroom on saadsifar.com',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: `${title} | Saad Sifar`,
    description,
    images: ['/projects/portfolio-2027/cover.jpg'],
  },
};

export default function Page() {
  return <Portfolio2027 />;
}
