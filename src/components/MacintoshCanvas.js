'use client';
import React, { useEffect, useRef, useState, useCallback } from 'react';
import * as THREE from 'three';
import './MacintoshCanvas.css';

const MacintoshCanvas = ({ activeSection = 'past' }) => {
  const mountRef = useRef(null);
  const [isLoaded, setIsLoaded] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  // References for animation & interactive state
  const mouseRef = useRef({ x: 0, y: 0, targetX: 0, targetY: 0 });
  const dragRef = useRef({
    active: false,
    startX: 0,
    startY: 0,
    rotX: 0,
    rotY: 0,
    targetRotX: 0,
    targetRotY: 0,
  });
  const modelGroupRef = useRef(null);
  const screenTextureRef = useRef(null);
  const decalTextureRef = useRef(null);
  const animFrameIdRef = useRef(null);
  const activeSectionRef = useRef(activeSection);

  useEffect(() => {
    activeSectionRef.current = activeSection;
    if (decalTextureRef.current) {
      decalTextureRef.current.renderDecals(activeSection);
      decalTextureRef.current.texture.needsUpdate = true;
    }
  }, [activeSection]);

  // 1. Retro CRT Screen Texture Generator
  const createScreenTexture = useCallback(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 384;
    const ctx = canvas.getContext('2d');

    const renderScreen = (section = 'past', time = 0) => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (section === 'past') {
        // Classic 1984 Macintosh Dark CRT with Phosphor Blue/Teal Glow
        const bgGrad = ctx.createLinearGradient(0, 0, 0, canvas.height);
        bgGrad.addColorStop(0, '#151b24');
        bgGrad.addColorStop(1, '#0e1219');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Subtle CRT scanlines
        ctx.fillStyle = 'rgba(255, 255, 255, 0.025)';
        for (let y = 0; y < canvas.height; y += 4) {
          ctx.fillRect(0, y, canvas.width, 2);
        }

        // Inner glowing border
        ctx.strokeStyle = 'rgba(184, 215, 229, 0.25)';
        ctx.lineWidth = 3;
        ctx.strokeRect(18, 18, canvas.width - 36, canvas.height - 36);

        // "hello" cursive drawing
        ctx.save();
        ctx.strokeStyle = '#c4e3f3';
        ctx.lineWidth = 13;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.shadowColor = 'rgba(184, 215, 229, 0.9)';
        ctx.shadowBlur = 14;

        ctx.beginPath();
        ctx.moveTo(80, 240);
        ctx.bezierCurveTo(140, 200, 160, 120, 140, 120);
        ctx.bezierCurveTo(115, 120, 110, 250, 110, 250);
        ctx.bezierCurveTo(110, 250, 110, 190, 140, 190);
        ctx.bezierCurveTo(170, 190, 135, 248, 160, 250);
        ctx.bezierCurveTo(210, 252, 240, 192, 210, 188);
        ctx.bezierCurveTo(180, 185, 175, 248, 215, 250);
        ctx.bezierCurveTo(270, 252, 310, 130, 280, 122);
        ctx.bezierCurveTo(250, 120, 240, 248, 275, 250);
        ctx.bezierCurveTo(315, 252, 365, 150, 335, 124);
        ctx.bezierCurveTo(305, 120, 290, 248, 330, 250);
        ctx.bezierCurveTo(345, 250, 365, 230, 375, 210);
        ctx.bezierCurveTo(385, 180, 410, 185, 410, 185);
        ctx.bezierCurveTo(435, 190, 430, 215, 430, 215);
        ctx.bezierCurveTo(430, 235, 410, 250, 385, 250);
        ctx.bezierCurveTo(360, 250, 375, 210, 430, 210);
        ctx.stroke();
        ctx.restore();

        // Blinking cursor
        const blink = Math.floor(time * 2) % 2 === 0;
        if (blink) {
          ctx.fillStyle = '#c4e3f3';
          ctx.fillRect(445, 226, 10, 22);
        }
      } else if (section === 'present') {
        // Modern code / research editor screen
        ctx.fillStyle = '#0b0f17';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Menu bar
        ctx.fillStyle = '#161c28';
        ctx.fillRect(0, 0, canvas.width, 36);

        // Window buttons
        ctx.fillStyle = '#ff5f56';
        ctx.beginPath();
        ctx.arc(24, 18, 5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffbd2e';
        ctx.beginPath();
        ctx.arc(40, 18, 5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#27c93f';
        ctx.beginPath();
        ctx.arc(56, 18, 5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
        ctx.font = '12px monospace';
        ctx.fillText('saad@macbook: ~/research/ai-hci', 80, 22);

        // Terminal content
        ctx.font = 'bold 16px monospace';
        ctx.fillStyle = '#46e3b7';
        ctx.fillText('⚡ python3 evaluate_models.py', 28, 75);

        ctx.font = '14px monospace';
        ctx.fillStyle = 'rgba(242, 242, 242, 0.75)';
        ctx.fillText('> NYU Abu Dhabi Research Lab', 28, 110);
        ctx.fillText('> Protein-LLM Embeddings: 99.4% Acc', 28, 140);
        ctx.fillText('> Active: HCI Systems & Web Development', 28, 170);

        // Progress bar
        ctx.fillStyle = '#161c28';
        ctx.fillRect(28, 205, canvas.width - 56, 14);
        ctx.fillStyle = '#46e3b7';
        ctx.fillRect(28, 205, (canvas.width - 56) * 0.88, 14);

        ctx.fillStyle = '#a9a1ff';
        ctx.font = '13px monospace';
        ctx.fillText('✦ 30+ Cities Explored • Building Next Gen Tools', 28, 260);

        // Animated pulse
        const pulse = 0.5 + Math.sin(time * 3) * 0.5;
        ctx.fillStyle = `rgba(70, 227, 183, ${0.4 + pulse * 0.5})`;
        ctx.beginPath();
        ctx.arc(canvas.width - 45, 70, 6, 0, Math.PI * 2);
        ctx.fill();
      } else {
        // Future Canvas screen
        ctx.fillStyle = '#0f0c18';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Glowing gradient circle in center of screen
        const grad = ctx.createRadialGradient(256, 192, 10, 256, 192, 170);
        grad.addColorStop(0, 'rgba(247, 193, 43, 0.35)');
        grad.addColorStop(0.4, 'rgba(245, 55, 249, 0.22)');
        grad.addColorStop(1, 'rgba(15, 12, 24, 0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.font = 'bold 22px Georgia, serif';
        ctx.fillStyle = '#f7c12b';
        ctx.textAlign = 'center';
        ctx.fillText('The Future Is A Blank Canvas.', 256, 165);

        ctx.font = '15px sans-serif';
        ctx.fillStyle = '#f537f9';
        ctx.fillText('✦ curiosity • discipline • craft ✦', 256, 210);

        ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
        ctx.font = '14px monospace';
        ctx.fillText('Keep building things that matter.', 256, 260);

        // Tiny floating sparkle stars
        for (let i = 0; i < 12; i++) {
          const sx = 60 + ((i * 73 + time * 15) % (canvas.width - 120));
          const sy = 60 + ((i * 47 + Math.sin(time + i) * 30 + 100) % (canvas.height - 120));
          const sa = 0.3 + 0.7 * Math.sin(time * 2 + i);
          ctx.fillStyle = `rgba(255, 255, 255, ${Math.max(0, sa)})`;
          ctx.beginPath();
          ctx.arc(sx, sy, 1.5, 0, Math.PI * 2);
          ctx.fill();
        }

        ctx.textAlign = 'left';
      }
    };

    renderScreen('past', 0);
    const texture = new THREE.CanvasTexture(canvas);
    texture.needsUpdate = true;
    return { texture, canvas, renderScreen };
  }, []);

  // 2. High-Resolution Decal / Sticker Texture Generator matching reference images
  const createDecalTexture = useCallback(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 1024;
    canvas.height = 1024;
    const ctx = canvas.getContext('2d');

    // Helper: Draw Nametag Sticker ("Hello my name is Saad Sifar")
    const drawNametag = (x, y, w, h, angle) => {
      ctx.save();
      ctx.translate(x + w / 2, y + h / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-w / 2, -h / 2);

      // Sticker shadow
      ctx.shadowColor = 'rgba(0, 0, 0, 0.35)';
      ctx.shadowBlur = 8;
      ctx.shadowOffsetY = 4;

      // Outer white border with rounded corners
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.roundRect(0, 0, w, h, 8);
      ctx.fill();

      ctx.shadowColor = 'transparent';

      // Red header
      ctx.fillStyle = '#8b151b';
      ctx.beginPath();
      ctx.roundRect(4, 4, w - 8, h * 0.42, [6, 6, 0, 0]);
      ctx.fill();

      // Red header text
      ctx.fillStyle = '#ffffff';
      ctx.font = `900 ${Math.round(h * 0.22)}px -apple-system, sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText('Hello', w / 2, h * 0.24);

      ctx.font = `600 ${Math.round(h * 0.1)}px -apple-system, sans-serif`;
      ctx.fillText('my name is', w / 2, h * 0.38);

      // Name cursive text
      ctx.fillStyle = '#111111';
      ctx.font = `italic 700 ${Math.round(h * 0.32)}px "Brush Script MT", "Caveat", "Segoe Script", cursive, sans-serif`;
      ctx.fillText('Saad Sifar', w / 2, h * 0.82);

      ctx.restore();
    };

    // Helper: Draw Python Sticker
    const drawPythonLogo = (x, y, size, angle = 0) => {
      ctx.save();
      ctx.translate(x + size / 2, y + size / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-size / 2, -size / 2);

      ctx.shadowColor = 'rgba(0, 0, 0, 0.3)';
      ctx.shadowBlur = 6;
      ctx.shadowOffsetY = 3;

      // White outline backing
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.roundRect(0, 0, size, size, 12);
      ctx.fill();
      ctx.shadowColor = 'transparent';

      // Blue snake (top left)
      ctx.fillStyle = '#3776ab';
      ctx.beginPath();
      ctx.roundRect(size * 0.1, size * 0.1, size * 0.55, size * 0.4, 8);
      ctx.roundRect(size * 0.35, size * 0.3, size * 0.3, size * 0.4, 6);
      ctx.fill();

      // Eye
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(size * 0.28, size * 0.22, size * 0.05, 0, Math.PI * 2);
      ctx.fill();

      // Yellow snake (bottom right)
      ctx.fillStyle = '#ffd43b';
      ctx.beginPath();
      ctx.roundRect(size * 0.35, size * 0.5, size * 0.55, size * 0.4, 8);
      ctx.roundRect(size * 0.35, size * 0.3, size * 0.3, size * 0.4, 6);
      ctx.fill();

      // Eye
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(size * 0.72, size * 0.78, size * 0.05, 0, Math.PI * 2);
      ctx.fill();

      ctx.restore();
    };

    // Helper: Draw C++ Sticker
    const drawCppLogo = (x, y, size, angle = 0) => {
      ctx.save();
      ctx.translate(x + size / 2, y + size / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-size / 2, -size / 2);

      ctx.shadowColor = 'rgba(0, 0, 0, 0.3)';
      ctx.shadowBlur = 6;
      ctx.shadowOffsetY = 3;

      // Hexagon backing
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.roundRect(2, 2, size - 4, size - 4, 10);
      ctx.fill();
      ctx.shadowColor = 'transparent';

      ctx.fillStyle = '#00599c';
      ctx.beginPath();
      ctx.roundRect(6, 6, size - 12, size - 12, 8);
      ctx.fill();

      ctx.fillStyle = '#ffffff';
      ctx.font = `bold ${Math.round(size * 0.44)}px -apple-system, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('C++', size / 2, size / 2);

      ctx.restore();
    };

    // Helper: Draw NYU Pennant & Badge
    const drawNYU = (x, y, w, h, angle = 0) => {
      ctx.save();
      ctx.translate(x + w / 2, y + h / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-w / 2, -h / 2);

      // Pennant triangle
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(w, h * 0.5);
      ctx.lineTo(0, h);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = '#57068c';
      ctx.beginPath();
      ctx.moveTo(3, 4);
      ctx.lineTo(w - 6, h * 0.5);
      ctx.lineTo(3, h - 4);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = '#ffffff';
      ctx.font = `900 ${Math.round(h * 0.42)}px -apple-system, sans-serif`;
      ctx.textAlign = 'left';
      ctx.fillText('NYU', 8, h * 0.65);

      ctx.restore();
    };

    // Helper: Draw UAE Flag Map Sticker
    const drawUAEMap = (x, y, w, h, angle = 0) => {
      ctx.save();
      ctx.translate(x + w / 2, y + h / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-w / 2, -h / 2);

      // Die cut white outline
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.roundRect(0, 0, w, h, 6);
      ctx.fill();

      // Flag stripes
      ctx.fillStyle = '#00732f'; // Green
      ctx.fillRect(w * 0.28, 2, w * 0.7, h * 0.32);
      ctx.fillStyle = '#ffffff'; // White
      ctx.fillRect(w * 0.28, h * 0.34, w * 0.7, h * 0.32);
      ctx.fillStyle = '#000000'; // Black
      ctx.fillRect(w * 0.28, h * 0.66, w * 0.7, h * 0.32);

      // Red vertical bar
      ctx.fillStyle = '#ff0000';
      ctx.fillRect(2, 2, w * 0.26, h - 4);

      ctx.fillStyle = '#111111';
      ctx.font = `600 ${Math.round(h * 0.2)}px -apple-system, sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText('UAE', w / 2, h * 0.94);

      ctx.restore();
    };

    // Helper: Draw Yellow Post-It Note ("Give it your best!")
    const drawPostItNote = (x, y, size, angle = 4) => {
      ctx.save();
      ctx.translate(x + size / 2, y + size / 2);
      ctx.rotate((angle * Math.PI) / 180);
      ctx.translate(-size / 2, -size / 2);

      // Soft paper shadow
      ctx.shadowColor = 'rgba(0, 0, 0, 0.4)';
      ctx.shadowBlur = 10;
      ctx.shadowOffsetY = 6;

      // Canary yellow note
      ctx.fillStyle = '#ffdf4a';
      ctx.beginPath();
      ctx.roundRect(0, 0, size, size, 2);
      ctx.fill();

      ctx.shadowColor = 'transparent';

      // Adhesive top bar
      ctx.fillStyle = 'rgba(255, 230, 0, 0.6)';
      ctx.fillRect(0, 0, size, size * 0.18);

      // Handwriting text
      ctx.fillStyle = '#1a1600';
      ctx.font = `bold ${Math.round(size * 0.19)}px "Caveat", "Comic Sans MS", cursive, sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText('Give it', size / 2, size * 0.44);
      ctx.fillText('your best!', size / 2, size * 0.72);

      ctx.restore();
    };

    const renderDecals = (section = 'past') => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (section === 'past') {
        // Computer-1 Style: Nametag on left, Python on right
        drawNametag(160, 680, 260, 160, -5);
        drawPythonLogo(720, 670, 110, 3);
      } else if (section === 'present') {
        // Computer-2 Style: Rich collection of university, travel, and code stickers
        drawNametag(180, 670, 240, 150, -4);
        drawNYU(220, 840, 140, 65, 8);
        drawUAEMap(440, 680, 95, 60, -3);
        drawCppLogo(640, 660, 90, -4);
        drawPythonLogo(750, 660, 95, 4);
      } else {
        // Computer-3 Style: All stickers + Yellow Post-It note on top-right
        drawNametag(180, 670, 240, 150, -4);
        drawNYU(220, 840, 140, 65, 8);
        drawUAEMap(440, 680, 95, 60, -3);
        drawCppLogo(640, 660, 90, -4);
        drawPythonLogo(750, 660, 95, 4);

        // Yellow Post-It note on top-right of CRT bezel
        drawPostItNote(760, 90, 170, 6);
      }
    };

    renderDecals('past');
    const texture = new THREE.CanvasTexture(canvas);
    texture.needsUpdate = true;
    return { texture, canvas, renderDecals };
  }, []);

  // 3. Build Authentic Procedural 3D Macintosh Model
  const buildProceduralMacintosh = useCallback((screenTexture, decalTexture) => {
    const macGroup = new THREE.Group();

    // Palette tokens for vintage Macintosh 128k/Plus
    const bodyColor = 0xd6cfc4; // Authentic Apple vintage platinum/beige
    const bezelColor = 0x1f2126; // Charcoal CRT bezel
    const darkAccent = 0x111317; // Interior slots / ports
    const goldColor = 0xc29b38; // Jack pins

    const bodyMaterial = new THREE.MeshStandardMaterial({
      color: bodyColor,
      roughness: 0.62,
      metalness: 0.05,
    });

    const bezelMaterial = new THREE.MeshStandardMaterial({
      color: bezelColor,
      roughness: 0.82,
      metalness: 0.1,
    });

    const slotMaterial = new THREE.MeshBasicMaterial({
      color: darkAccent,
    });

    // --- A. Main Upper Chassis ---
    const chassisWidth = 2.4;
    const chassisHeight = 2.7;
    const chassisDepth = 2.2;
    const chassisGeo = new THREE.BoxGeometry(chassisWidth, chassisHeight, chassisDepth);
    const chassisMesh = new THREE.Mesh(chassisGeo, bodyMaterial);
    chassisMesh.position.set(0, 0.35, -0.1);
    chassisMesh.castShadow = true;
    chassisMesh.receiveShadow = true;
    macGroup.add(chassisMesh);

    // Front Beveled Chamfer Frame (classic 45-degree vintage edges)
    const chamferLeft = new THREE.Mesh(
      new THREE.BoxGeometry(0.12, chassisHeight - 0.05, 0.12),
      bodyMaterial
    );
    chamferLeft.position.set(-chassisWidth / 2 + 0.06, 0.35, 1.02);
    chamferLeft.rotation.y = Math.PI / 4;
    macGroup.add(chamferLeft);

    const chamferRight = new THREE.Mesh(
      new THREE.BoxGeometry(0.12, chassisHeight - 0.05, 0.12),
      bodyMaterial
    );
    chamferRight.position.set(chassisWidth / 2 - 0.06, 0.35, 1.02);
    chamferRight.rotation.y = Math.PI / 4;
    macGroup.add(chamferRight);

    const chamferTop = new THREE.Mesh(
      new THREE.BoxGeometry(chassisWidth - 0.05, 0.12, 0.12),
      bodyMaterial
    );
    chamferTop.position.set(0, 0.35 + chassisHeight / 2 - 0.06, 1.02);
    chamferTop.rotation.x = Math.PI / 4;
    macGroup.add(chamferTop);

    // --- B. Top Carrying Handle Recess ---
    const handlePocket = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.12, 0.5), slotMaterial);
    handlePocket.position.set(0, 0.35 + chassisHeight / 2 - 0.04, -0.1);
    macGroup.add(handlePocket);

    // --- C. Pedestal Chin (Base) ---
    const chinWidth = 2.32;
    const chinHeight = 0.65;
    const chinDepth = 2.12;
    const chinGeo = new THREE.BoxGeometry(chinWidth, chinHeight, chinDepth);
    const chinMesh = new THREE.Mesh(chinGeo, bodyMaterial);
    chinMesh.position.set(0, -1.25, -0.05);
    chinMesh.castShadow = true;
    chinMesh.receiveShadow = true;
    macGroup.add(chinMesh);

    // Horizontal Shadow Gap between chassis and chin
    const grooveMesh = new THREE.Mesh(
      new THREE.BoxGeometry(chinWidth + 0.02, 0.03, 0.06),
      slotMaterial
    );
    grooveMesh.position.set(0, -0.96, 1.0);
    macGroup.add(grooveMesh);

    // --- D. CRT Bezel Frame (Recessed Dark Window) ---
    const bezelWidth = 1.76;
    const bezelHeight = 1.48;
    const bezelDepth = 0.06;
    const bezelGeo = new THREE.BoxGeometry(bezelWidth, bezelHeight, bezelDepth);
    const bezelMesh = new THREE.Mesh(bezelGeo, bezelMaterial);
    bezelMesh.position.set(0, 0.55, 1.02);
    macGroup.add(bezelMesh);

    // --- E. CRT Display Glass (Curved Glowing Screen) ---
    // Curved sphere segment / cylinder segment to simulate authentic 9-inch CRT glass
    const screenWidth = 1.5;
    const screenHeight = 1.18;
    const screenGeo = new THREE.PlaneGeometry(screenWidth, screenHeight, 16, 16);

    // Add gentle convex curvature to the screen vertices
    const pos = screenGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const u = pos.getX(i) / (screenWidth / 2);
      const v = pos.getY(i) / (screenHeight / 2);
      const r2 = u * u + v * v;
      pos.setZ(i, Math.max(0, (1 - r2) * 0.045));
    }
    screenGeo.computeVertexNormals();

    const screenMaterial = new THREE.MeshBasicMaterial({
      map: screenTexture,
      toneMapped: false,
    });
    const screenMesh = new THREE.Mesh(screenGeo, screenMaterial);
    screenMesh.position.set(0, 0.55, 1.06);
    macGroup.add(screenMesh);

    // --- F. 3.5" Sony Floppy Disk Drive Slot ---
    const driveSlotGroup = new THREE.Group();
    driveSlotGroup.position.set(0.32, -0.44, 1.01);

    // Horizontal slot cutout
    const slotMain = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.07, 0.12), slotMaterial);
    driveSlotGroup.add(slotMain);

    // Eject button notch on the right
    const ejectNotch = new THREE.Mesh(
      new THREE.BoxGeometry(0.24, 0.14, 0.08),
      new THREE.MeshStandardMaterial({
        color: 0xc8c2b7,
        roughness: 0.7,
      })
    );
    ejectNotch.position.set(0.38, 0, 0.02);
    driveSlotGroup.add(ejectNotch);

    const ejectPinHole = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.1), slotMaterial);
    ejectPinHole.position.set(0.44, 0, 0.03);
    driveSlotGroup.add(ejectPinHole);

    macGroup.add(driveSlotGroup);

    // --- G. Modular Keyboard Jack (RJ11) on Chin ---
    const jackGroup = new THREE.Group();
    jackGroup.position.set(0.72, -1.24, 1.02);

    const jackIndent = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.22, 0.08), slotMaterial);
    jackGroup.add(jackIndent);

    const goldPin = new THREE.Mesh(
      new THREE.BoxGeometry(0.08, 0.04, 0.02),
      new THREE.MeshStandardMaterial({
        color: goldColor,
        metalness: 0.8,
        roughness: 0.3,
      })
    );
    goldPin.position.set(0, -0.02, 0.02);
    jackGroup.add(goldPin);

    macGroup.add(jackGroup);

    // --- H. Decals / Stickers Overlay Plane ---
    const decalGeo = new THREE.PlaneGeometry(chassisWidth - 0.04, chassisHeight + chinHeight);
    const decalMat = new THREE.MeshBasicMaterial({
      map: decalTexture,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
    });
    const decalMesh = new THREE.Mesh(decalGeo, decalMat);
    decalMesh.position.set(0, -0.05, 1.07);
    macGroup.add(decalMesh);

    // --- I. Rear Ventilation Grille & I/O Ports ---
    // Grille slats on back
    for (let i = 0; i < 8; i++) {
      const vent = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.035, 0.04), slotMaterial);
      vent.position.set(0, 0.6 + i * 0.11, -1.21);
      macGroup.add(vent);
    }

    // Recessed Rear Port Bay
    const portBay = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.45, 0.08), slotMaterial);
    portBay.position.set(0, -0.65, -1.18);
    macGroup.add(portBay);

    // 4 Rubber Foot Pads on bottom
    const footMat = new THREE.MeshBasicMaterial({ color: 0x111111 });
    const footPositions = [
      [-0.85, -1.58, -0.7],
      [0.85, -1.58, -0.7],
      [-0.85, -1.58, 0.7],
      [0.85, -1.58, 0.7],
    ];
    footPositions.forEach(([fx, fy, fz]) => {
      const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.04, 16), footMat);
      foot.position.set(fx, fy, fz);
      macGroup.add(foot);
    });

    // Normalize scale & center
    macGroup.scale.setScalar(0.72);
    macGroup.position.set(0, 0.05, 0);

    return macGroup;
  }, []);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth || 400;
    const height = container.clientHeight || 440;

    // 1. Scene
    const scene = new THREE.Scene();

    // 2. Camera
    const camera = new THREE.PerspectiveCamera(36, width / height, 0.1, 100);
    camera.position.set(0, 0.1, 4.4);

    // 3. Renderer
    const renderer = new THREE.WebGLRenderer({
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance',
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.3;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(renderer.domElement);

    // 4. Studio Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 1.3);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight(0xfff7ed, 2.2);
    keyLight.position.set(3.5, 4.0, 4.5);
    keyLight.castShadow = true;
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight(0xa5b8ff, 1.2);
    fillLight.position.set(-3.5, -0.5, 3.0);
    scene.add(fillLight);

    const rimLight = new THREE.DirectionalLight(0xffdfa8, 1.6);
    rimLight.position.set(0, 4.5, -3.5);
    scene.add(rimLight);

    const screenLight = new THREE.PointLight(0xc4e3f3, 1.2, 3.5);
    screenLight.position.set(0, 0.4, 1.2);
    scene.add(screenLight);

    // 5. Model Group
    const modelGroup = new THREE.Group();
    scene.add(modelGroup);
    modelGroupRef.current = modelGroup;

    // 6. Textures
    const { texture: screenTexture, renderScreen } = createScreenTexture();
    screenTextureRef.current = { texture: screenTexture, renderScreen };

    const { texture: decalTexture, renderDecals } = createDecalTexture();
    decalTextureRef.current = { texture: decalTexture, renderDecals };

    // 7. Assemble Macintosh Model
    const macintoshMesh = buildProceduralMacintosh(screenTexture, decalTexture);
    modelGroup.add(macintoshMesh);

    // Set initial gentle aesthetic rotation
    modelGroup.rotation.y = -0.2;
    modelGroup.rotation.x = 0.08;
    setIsLoaded(true);

    // 8. Interactive Mouse Movement Tracking
    const handlePointerMove = (e) => {
      if (dragRef.current.active) {
        const deltaX = e.clientX - dragRef.current.startX;
        const deltaY = e.clientY - dragRef.current.startY;
        dragRef.current.targetRotY = dragRef.current.rotY + deltaX * 0.012;
        dragRef.current.targetRotX = dragRef.current.rotX + deltaY * 0.01;
      } else {
        const nx = (e.clientX / window.innerWidth - 0.5) * 2;
        const ny = (e.clientY / window.innerHeight - 0.5) * 2;
        mouseRef.current.targetX = nx;
        mouseRef.current.targetY = ny;
      }
    };

    const handlePointerDown = (e) => {
      dragRef.current.active = true;
      dragRef.current.startX = e.clientX;
      dragRef.current.startY = e.clientY;
      dragRef.current.rotX = dragRef.current.targetRotX;
      dragRef.current.rotY = dragRef.current.targetRotY;
      setIsDragging(true);
    };

    const handlePointerUp = () => {
      dragRef.current.active = false;
      setIsDragging(false);
    };

    window.addEventListener('pointermove', handlePointerMove);
    window.addEventListener('pointerup', handlePointerUp);
    container.addEventListener('pointerdown', handlePointerDown);

    // 9. Resize Handling
    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      if (w === 0 || h === 0) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };

    const resizeObserver = new ResizeObserver(handleResize);
    resizeObserver.observe(container);

    // 10. Animation Render Loop
    let clock = new THREE.Clock();

    const animate = () => {
      animFrameIdRef.current = requestAnimationFrame(animate);

      const elapsedTime = clock.getElapsedTime();

      // Update Screen Canvas
      if (screenTextureRef.current) {
        screenTextureRef.current.renderScreen(activeSectionRef.current, elapsedTime);
        screenTextureRef.current.texture.needsUpdate = true;
      }

      // Base rotation depending on active section
      let baseTargetY = -0.2;
      let baseTargetX = 0.08;
      if (activeSectionRef.current === 'present') {
        baseTargetY = 0.32;
        baseTargetX = 0.05;
      } else if (activeSectionRef.current === 'future') {
        baseTargetY = 0.0;
        baseTargetX = 0.12;
      }

      // Smooth Cursor Parallax Easing
      mouseRef.current.x += (mouseRef.current.targetX - mouseRef.current.x) * 0.06;
      mouseRef.current.y += (mouseRef.current.targetY - mouseRef.current.y) * 0.06;

      // Smooth Drag Easing (spring back when released)
      if (!dragRef.current.active) {
        dragRef.current.targetRotX *= 0.95;
        dragRef.current.targetRotY *= 0.95;
      }
      dragRef.current.rotX += (dragRef.current.targetRotX - dragRef.current.rotX) * 0.1;
      dragRef.current.rotY += (dragRef.current.targetRotY - dragRef.current.rotY) * 0.1;

      // Subtle organic floating bobbing
      const floatOffset = Math.sin(elapsedTime * 1.5) * 0.035;
      const floatTilt = Math.sin(elapsedTime * 1.0) * 0.015;

      if (modelGroupRef.current) {
        modelGroupRef.current.position.y = floatOffset;
        modelGroupRef.current.rotation.y =
          baseTargetY + mouseRef.current.x * 0.38 + dragRef.current.rotY;
        modelGroupRef.current.rotation.x =
          baseTargetX - mouseRef.current.y * 0.25 + dragRef.current.rotX;
        modelGroupRef.current.rotation.z = floatTilt;
      }

      renderer.render(scene, camera);
    };

    animate();

    return () => {
      window.removeEventListener('pointermove', handlePointerMove);
      window.removeEventListener('pointerup', handlePointerUp);
      container.removeEventListener('pointerdown', handlePointerDown);
      resizeObserver.disconnect();
      if (animFrameIdRef.current) {
        cancelAnimationFrame(animFrameIdRef.current);
      }
      if (renderer.domElement && container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
      renderer.dispose();
      screenTexture.dispose();
      decalTexture.dispose();
    };
  }, [createScreenTexture, createDecalTexture, buildProceduralMacintosh]);

  return (
    <div
      ref={mountRef}
      className={`macintosh-canvas-container ${isDragging ? 'dragging' : ''}`}
      style={{ opacity: isLoaded ? 1 : 0, transition: 'opacity 0.6s ease' }}
      title="Click and drag to rotate the 3D Macintosh"
    >
      <span className="macintosh-canvas-hint">✦ Drag to rotate in 3D ✦</span>
    </div>
  );
};

export default MacintoshCanvas;
