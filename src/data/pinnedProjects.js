// The cards on the corkboard in the room. Keys match blender/cozy-room/art_src/pins.py. `about` appears under a card when it is hovered, and with `picture` in the Projects app on the computer (`upright`: not wider than it is tall).
const pinnedProjects = [
  { key: 'adventrip', name: 'AdvenTrip', href: '/projects/adventrip', about: 'A social travel app for finding, sharing and planning trips. Built at CalHacks.', picture: '/projects/adventrip/poster.webp', upright: true },
  { key: 'fieldnotes', name: 'Fieldnotes', href: '/projects/fieldnotes', about: 'An open-source read-it-later app, built with a team at NYU.', picture: '/projects/fieldnotes/app-dark.webp' },
  { key: 'lotus', name: 'Lotus Pay', href: '/projects/lotus-pay', about: 'A concept for helping Sri Lankan freelancers get paid by clients anywhere in the world.', picture: '/projects/lotus-pay/card.webp' },
  { key: 'redlookit', name: 'Redlookit', href: '/projects/redlookit', about: 'Reddit disguised as Microsoft Outlook. More than 150,000 people have used it.', picture: '/projectthumbnails/redlookit-2.jpeg' },
  { key: 'unlearning', name: 'Unlearning backdoor', href: '/projects/unlearning-backdoor', about: 'Research on a backdoor that stays asleep until a model is asked to forget.', picture: '/research/unlearning-backdoor/trigger-delta.png', upright: true },
  { key: 'worldle', name: 'Worldle', href: 'https://geo-global-game.vercel.app/', about: 'A geography game inspired by Wordle: guess the country.', picture: '/projectthumbnails/worldle.webp', upright: true },
  { key: 'room', name: 'This room', href: '/projects/portfolio-2027', about: 'How I made this 3D room and the rest of the site.', picture: '/projectthumbnails/portfolioroom-2027.webp', upright: true },
  { key: 'agent', name: 'Food ordering agent', href: '/projects/local-ai-agent', about: 'An AI agent that takes food orders, running on a local model.', picture: '/projectthumbnails/chatbot.webp', upright: true },
  { key: 'focus', name: 'FocusBoost', href: '/projects/focusboost', about: 'A VR learning platform for children with ADHD.', picture: '/projectthumbnails/focusboost-2.webp', upright: true },
  { key: 'paper', name: 'Requisition errors', href: '/projects/requisition-errors', about: 'A published study on whether a short orientation helps new doctors fill in lab request forms.' },
];
export default pinnedProjects;
