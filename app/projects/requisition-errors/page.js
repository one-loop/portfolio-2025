import RequisitionErrors from '../../../src/views/RequisitionErrors';

const title = 'Reducing Errors in Histopathology Requisitions';
const description =
  'An overview of a published study on whether a short orientation for new intern doctors makes histopathology request forms more complete: 8,396 forms from a Sri Lankan university hospital, with 12 of 20 fields filled in significantly more often afterwards.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/requisition-errors',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/requisition-errors',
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
  return <RequisitionErrors />;
}
