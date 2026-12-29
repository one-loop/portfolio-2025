import Contact from '../../src/views/Contact';

export const metadata = {
  title: 'Contact',
  description: 'Get in touch with Saad Sifar for software engineering roles, research collaborations, freelance projects, or general inquiries.',
  alternates: {
    canonical: 'https://saadsifar.com/contact',
  },
  openGraph: {
    title: 'Contact | Saad Sifar',
    description: 'Get in touch with Saad Sifar for software engineering roles, research collaborations, freelance projects, or general inquiries.',
    url: 'https://saadsifar.com/contact',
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
    title: 'Contact | Saad Sifar',
    description: 'Get in touch with Saad Sifar for software engineering roles, research collaborations, freelance projects, or general inquiries.',
    images: ['/images/preview.jpg'],
  },
};

export default function Page() {
  return <Contact />;
}
