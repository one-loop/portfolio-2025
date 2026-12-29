import LocalLlmChatbot from '../../../src/views/LocalLlmChatbot';

const title = 'Local AI Agent for Food Ordering';
const description =
  'A dining hall assistant for NYU Abu Dhabi that runs on a local Qwen 2.5 model via Ollama: menu lookups grounded in a menu service, embedding-based item matching, validated ordering, and printed order tickets.';

export const metadata = {
  title,
  description,
  alternates: {
    canonical: 'https://saadsifar.com/projects/local-ai-agent',
  },
  openGraph: {
    title: `${title} | Saad Sifar`,
    description,
    url: 'https://saadsifar.com/projects/local-ai-agent',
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
  return <LocalLlmChatbot />;
}
