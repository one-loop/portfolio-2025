'use client';
import React, { useEffect, useRef, useState, useCallback } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import './MacintoshCanvas.css';

const MacintoshCanvas = ({ activeSection = 'past' }) => {
  const mountRef = useRef(null);
  const [isLoaded, setIsLoaded] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  // References for animation state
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
  const screenMeshRef = useRef(null);
  const screenTextureRef = useRef(null);
  const animFrameIdRef = useRef(null);
  const activeSectionRef = useRef(activeSection);

  useEffect(() => {
    activeSectionRef.current = activeSection;
  }, [activeSection]);

  // Create retro CRT screen canvas texture
  const createScreenTexture = useCallback(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 384;
    const ctx = canvas.getContext('2d');

    const renderScreen = (section = 'past', time = 0) => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (section === 'past') {
        // Classic 1984 Macintosh Cream/Beige Screen with "hello"
        ctx.fillStyle = '#1e222d';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Subtle CRT scanlines
        ctx.fillStyle = 'rgba(255, 255, 255, 0.03)';
        for (let y = 0; y < canvas.height; y += 4) {
          ctx.fillRect(0, y, canvas.width, 2);
        }

        // Inner glowing border
        ctx.strokeStyle = 'rgba(184, 215, 229, 0.35)';
        ctx.lineWidth = 4;
        ctx.strokeRect(16, 16, canvas.width - 32, canvas.height - 32);

        // "hello" cursive drawing
        ctx.save();
        ctx.strokeStyle = '#b8d7e5';
        ctx.lineWidth = 14;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.shadowColor = 'rgba(184, 215, 229, 0.8)';
        ctx.shadowBlur = 12;

        ctx.beginPath();
        // Scaled and centered "hello" stroke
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

        // Little blinking cursor
        const blink = Math.floor(time * 2) % 2 === 0;
        if (blink) {
          ctx.fillStyle = '#b8d7e5';
          ctx.fillRect(445, 230, 12, 22);
        }
      } else if (section === 'present') {
        // Modern code / research editor screen
        ctx.fillStyle = '#0f141c';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Menu bar
        ctx.fillStyle = '#1b2230';
        ctx.fillRect(0, 0, canvas.width, 36);

        // Window buttons
        ctx.fillStyle = '#ff5f56';
        ctx.beginPath();
        ctx.arc(24, 18, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffbd2e';
        ctx.beginPath();
        ctx.arc(42, 18, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#27c93f';
        ctx.beginPath();
        ctx.arc(60, 18, 6, 0, Math.PI * 2);
        ctx.fill();

        // Terminal text
        ctx.font = 'bold 18px monospace';
        ctx.fillStyle = '#46e3b7';
        ctx.fillText('~/saad-research $ python3 model.py', 28, 75);

        ctx.font = '16px monospace';
        ctx.fillStyle = 'rgba(242, 242, 242, 0.7)';
        ctx.fillText('> Loading Protein LLM weights...', 28, 115);
        ctx.fillText('> Epoch 42/50 | Loss: 0.0142', 28, 150);

        ctx.fillStyle = '#a9a1ff';
        ctx.fillText('> NYU Abu Dhabi • Travel 30+ Cities', 28, 190);

        // Progress bar
        ctx.fillStyle = '#1b2230';
        ctx.fillRect(28, 220, canvas.width - 56, 16);
        ctx.fillStyle = 'linear-gradient(to right, #46e3b7, #a9a1ff)';
        ctx.fillStyle = '#46e3b7';
        ctx.fillRect(28, 220, (canvas.width - 56) * 0.84, 16);

        ctx.fillStyle = '#e2e8f0';
        ctx.font = '15px monospace';
        ctx.fillText('⚡ Human-Computer Interaction & AI', 28, 280);
      } else {
        // Future Canvas screen
        ctx.fillStyle = '#13111c';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Glowing gradient circle in center of screen
        const grad = ctx.createRadialGradient(256, 192, 20, 256, 192, 160);
        grad.addColorStop(0, 'rgba(247, 193, 43, 0.4)');
        grad.addColorStop(0.5, 'rgba(245, 55, 249, 0.25)');
        grad.addColorStop(1, 'rgba(19, 17, 28, 0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.font = 'bold 22px serif';
        ctx.fillStyle = '#f7c12b';
        ctx.textAlign = 'center';
        ctx.fillText('The Future Is A Blank Canvas.', 256, 170);

        ctx.font = '16px sans-serif';
        ctx.fillStyle = '#f537f9';
        ctx.fillText('✦ curiosity • discipline • craft ✦', 256, 215);

        ctx.fillStyle = 'rgba(255, 255, 255, 0.5)';
        ctx.font = '14px monospace';
        ctx.fillText('Keep building things that matter.', 256, 260);
        ctx.textAlign = 'left';
      }
    };

    renderScreen('past', 0);
    const texture = new THREE.CanvasTexture(canvas);
    texture.needsUpdate = true;

    return { texture, canvas, renderScreen };
  }, []);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth || 400;
    const height = container.clientHeight || 440;

    // 1. Scene
    const scene = new THREE.Scene();

    // 2. Camera
    const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 100);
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
    renderer.toneMappingExposure = 1.35;
    container.appendChild(renderer.domElement);

    // 4. Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 1.2);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
    keyLight.position.set(3, 4, 4);
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight(0x8fa8ff, 1.4);
    fillLight.position.set(-3, -1, 3);
    scene.add(fillLight);

    const rimLight = new THREE.DirectionalLight(0xffe2a3, 1.8);
    rimLight.position.set(0, 4, -3);
    scene.add(rimLight);

    const screenLight = new THREE.PointLight(0xb8d7e5, 1.5, 3);
    screenLight.position.set(0, 0.3, 1.2);
    scene.add(screenLight);

    // 5. Model Group
    const modelGroup = new THREE.Group();
    scene.add(modelGroup);
    modelGroupRef.current = modelGroup;

    // 6. Setup Screen Canvas Texture
    const { texture: screenTexture, canvas: screenCanvas, renderScreen } = createScreenTexture();
    screenTextureRef.current = { texture: screenTexture, renderScreen };

    // 7. Load 3D Macintosh Model
    const loader = new GLTFLoader();
    loader.load(
      '/models/macintosh.gltf',
      (gltf) => {
        const model = gltf.scene;

        // Compute Bounding Box and Center Model
        const box = new THREE.Box3().setFromObject(model);
        const center = new THREE.Vector3();
        box.getCenter(center);
        const size = new THREE.Vector3();
        box.getSize(size);

        // Normalize Scale
        const maxDim = Math.max(size.x, size.y, size.z);
        const scaleFactor = 2.5 / maxDim;
        model.scale.setScalar(scaleFactor);
        model.position.sub(center.multiplyScalar(scaleFactor));

        // Refine Materials & Screen Texture
        model.traverse((child) => {
          if (child.isMesh) {
            child.castShadow = true;
            child.receiveShadow = true;

            // Check if this is the screen mesh ("Cube")
            if (child.name.toLowerCase().includes('cube')) {
              screenMeshRef.current = child;
              child.material = new THREE.MeshBasicMaterial({
                map: screenTexture,
                toneMapped: false,
              });
            } else {
              // Enhance casing with subtle matte vintage plastic material
              if (child.material) {
                child.material.roughness = 0.55;
                child.material.metalness = 0.08;
                child.material.needsUpdate = true;
              }
            }
          }
        });

        // Set initial gentle aesthetic rotation
        modelGroup.rotation.y = -0.22;
        modelGroup.rotation.x = 0.08;
        modelGroup.add(model);
        setIsLoaded(true);
      },
      undefined,
      (err) => {
        console.error('Error loading Macintosh 3D model:', err);
      }
    );

    // 8. Interactive Mouse Movement Tracking
    const handlePointerMove = (e) => {
      if (dragRef.current.active) {
        const deltaX = e.clientX - dragRef.current.startX;
        const deltaY = e.clientY - dragRef.current.startY;
        dragRef.current.targetRotY = dragRef.current.rotY + deltaX * 0.012;
        dragRef.current.targetRotX = dragRef.current.rotX + deltaY * 0.01;
      } else {
        const rect = container.getBoundingClientRect();
        // Normalized coordinates relative to window center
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
      let baseTargetY = -0.22;
      let baseTargetX = 0.08;
      if (activeSectionRef.current === 'present') {
        baseTargetY = 0.35;
        baseTargetX = 0.05;
      } else if (activeSectionRef.current === 'future') {
        baseTargetY = 0.0;
        baseTargetX = 0.12;
      }

      // Smooth Cursor Parallax Easing
      mouseRef.current.x += (mouseRef.current.targetX - mouseRef.current.x) * 0.06;
      mouseRef.current.y += (mouseRef.current.targetY - mouseRef.current.y) * 0.06;

      // Smooth Drag Easing (spring back to 0 when released)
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
          baseTargetY + mouseRef.current.x * 0.4 + dragRef.current.rotY;
        modelGroupRef.current.rotation.x =
          baseTargetX - mouseRef.current.y * 0.28 + dragRef.current.rotX;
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
    };
  }, [createScreenTexture]);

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
