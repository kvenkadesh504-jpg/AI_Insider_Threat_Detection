/**
 * 3D Cyber Neural & Threat Defense Animation Background
 * Uses Three.js for a high-performance 3D particle wavefield,
 * interconnected AI neural nodes, and floating holographic cyber polyhedrons.
 */

(function () {
  'use strict';

  // Check WebGL availability
  function isWebGLAvailable() {
    try {
      const canvas = document.createElement('canvas');
      return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
    } catch (e) {
      return false;
    }
  }

  function initCyber3DBackground() {
    if (!isWebGLAvailable() || typeof THREE === 'undefined') return;

    // Check if canvas already exists
    let canvas = document.getElementById('cyber-3d-bg');
    if (!canvas) {
      canvas = document.createElement('canvas');
      canvas.id = 'cyber-3d-bg';
      canvas.style.position = 'fixed';
      canvas.style.top = '0';
      canvas.style.left = '0';
      canvas.style.width = '100vw';
      canvas.style.height = '100vh';
      canvas.style.zIndex = '0';
      canvas.style.pointerEvents = 'none';
      canvas.style.opacity = '0.75';
      document.body.prepend(canvas);
    }

    // --- Three.js Setup ---
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x090d14, 0.0012);

    const camera = new THREE.PerspectiveCamera(
      60,
      window.innerWidth / window.innerHeight,
      1,
      2000
    );
    camera.position.z = 700;
    camera.position.y = 150;

    const renderer = new THREE.WebGLRenderer({
      canvas: canvas,
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance'
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    // --- 1. Cyber 3D Particle Wave Field ---
    const SEPARATION = 45;
    const AMOUNTX = 45;
    const AMOUNTY = 45;
    const numParticles = AMOUNTX * AMOUNTY;

    const positions = new Float32Array(numParticles * 3);
    const scales = new Float32Array(numParticles);
    const colors = new Float32Array(numParticles * 3);

    const cyan = new THREE.Color(0x22d3c9);
    const blue = new THREE.Color(0x5b8cff);
    const purple = new THREE.Color(0x8b5cf6);

    let i = 0, j = 0;
    for (let ix = 0; ix < AMOUNTX; ix++) {
      for (let iy = 0; iy < AMOUNTY; iy++) {
        positions[i] = ix * SEPARATION - ((AMOUNTX * SEPARATION) / 2); // x
        positions[i + 1] = 0; // y
        positions[i + 2] = iy * SEPARATION - ((AMOUNTY * SEPARATION) / 2); // z

        scales[j] = 2.5;

        // Gradient color from Cyan to Deep Blue
        const mixedColor = cyan.clone().lerp(blue, (ix + iy) / (AMOUNTX + AMOUNTY));
        colors[i] = mixedColor.r;
        colors[i + 1] = mixedColor.g;
        colors[i + 2] = mixedColor.b;

        i += 3;
        j++;
      }
    }

    const waveGeometry = new THREE.BufferGeometry();
    waveGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    waveGeometry.setAttribute('scale', new THREE.BufferAttribute(scales, 1));
    waveGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    // Custom glowing particle texture via Canvas
    function createParticleTexture() {
      const pCanvas = document.createElement('canvas');
      pCanvas.width = 64;
      pCanvas.height = 64;
      const ctx = pCanvas.getContext('2d');
      const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
      grad.addColorStop(0, 'rgba(255, 255, 255, 1)');
      grad.addColorStop(0.2, 'rgba(34, 211, 201, 0.8)');
      grad.addColorStop(0.6, 'rgba(91, 140, 255, 0.3)');
      grad.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 64, 64);
      const texture = new THREE.Texture(pCanvas);
      texture.needsUpdate = true;
      return texture;
    }

    const particleMaterial = new THREE.PointsMaterial({
      size: 7,
      map: createParticleTexture(),
      vertexColors: true,
      transparent: true,
      opacity: 0.8,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });

    const waveParticles = new THREE.Points(waveGeometry, particleMaterial);
    waveParticles.position.y = -180;
    scene.add(waveParticles);

    // --- 2. Floating AI Neural Constellation Nodes & Connected Lines ---
    const nodeCount = 55;
    const nodeGeometry = new THREE.BufferGeometry();
    const nodePositions = new Float32Array(nodeCount * 3);
    const nodeVelocities = [];

    for (let k = 0; k < nodeCount; k++) {
      nodePositions[k * 3] = (Math.random() - 0.5) * 1200;
      nodePositions[k * 3 + 1] = (Math.random() - 0.5) * 600 + 100;
      nodePositions[k * 3 + 2] = (Math.random() - 0.5) * 800;

      nodeVelocities.push({
        x: (Math.random() - 0.5) * 0.4,
        y: (Math.random() - 0.5) * 0.4,
        z: (Math.random() - 0.5) * 0.4
      });
    }

    nodeGeometry.setAttribute('position', new THREE.BufferAttribute(nodePositions, 3));

    const nodeMaterial = new THREE.PointsMaterial({
      size: 9,
      map: createParticleTexture(),
      color: 0x22d3c9,
      transparent: true,
      opacity: 0.9,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });

    const nodes = new THREE.Points(nodeGeometry, nodeMaterial);
    scene.add(nodes);

    // Dynamic Connections Line Segment
    const maxConnections = (nodeCount * (nodeCount - 1)) / 2;
    const linePositions = new Float32Array(maxConnections * 6);
    const lineColors = new Float32Array(maxConnections * 6);

    const lineGeometry = new THREE.BufferGeometry();
    lineGeometry.setAttribute('position', new THREE.BufferAttribute(linePositions, 3).setUsage(THREE.DynamicDrawUsage));
    lineGeometry.setAttribute('color', new THREE.BufferAttribute(lineColors, 3).setUsage(THREE.DynamicDrawUsage));

    const lineMaterial = new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: 0.35,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });

    const connectionLines = new THREE.LineSegments(lineGeometry, lineMaterial);
    scene.add(connectionLines);

    // --- 3. Floating 3D Holographic Cyber Defense Polyhedrons ---
    const polyGroup = new THREE.Group();

    const icosaGeometry = new THREE.IcosahedronGeometry(75, 1);
    const icosaWireframe = new THREE.WireframeGeometry(icosaGeometry);
    const icosaLineMaterial = new THREE.LineBasicMaterial({
      color: 0x22d3c9,
      transparent: true,
      opacity: 0.4,
      blending: THREE.AdditiveBlending
    });
    const icosaMesh = new THREE.LineSegments(icosaWireframe, icosaLineMaterial);
    icosaMesh.position.set(-350, 120, -100);
    polyGroup.add(icosaMesh);

    // Secondary Torus knot for AI shield simulation
    const torusGeometry = new THREE.TorusGeometry(55, 12, 16, 50);
    const torusWireframe = new THREE.WireframeGeometry(torusGeometry);
    const torusMaterial = new THREE.LineBasicMaterial({
      color: 0x5b8cff,
      transparent: true,
      opacity: 0.3,
      blending: THREE.AdditiveBlending
    });
    const torusMesh = new THREE.LineSegments(torusWireframe, torusMaterial);
    torusMesh.position.set(380, 80, -150);
    polyGroup.add(torusMesh);

    // Octahedron core
    const octaGeometry = new THREE.OctahedronGeometry(45, 0);
    const octaWireframe = new THREE.WireframeGeometry(octaGeometry);
    const octaMaterial = new THREE.LineBasicMaterial({
      color: 0x8b5cf6,
      transparent: true,
      opacity: 0.35,
      blending: THREE.AdditiveBlending
    });
    const octaMesh = new THREE.LineSegments(octaWireframe, octaMaterial);
    octaMesh.position.set(0, 240, -250);
    polyGroup.add(octaMesh);

    scene.add(polyGroup);

    // --- 4. Interactive Mouse Parallax ---
    let mouseX = 0;
    let mouseY = 0;
    let targetCameraX = 0;
    let targetCameraY = 150;

    window.addEventListener('mousemove', function (e) {
      mouseX = (e.clientX - window.innerWidth / 2);
      mouseY = (e.clientY - window.innerHeight / 2);
      targetCameraX = mouseX * 0.45;
      targetCameraY = 150 - (mouseY * 0.35);
    }, { passive: true });

    // Window Resize Handler
    window.addEventListener('resize', function () {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    // --- 5. Animation Loop ---
    let count = 0;
    let isVisible = true;

    document.addEventListener('visibilitychange', function () {
      isVisible = !document.hidden;
    });

    function animate() {
      requestAnimationFrame(animate);
      if (!isVisible) return;

      count += 0.035;

      // 1. Update 3D Wave Particles
      const posArray = waveGeometry.attributes.position.array;
      let pIdx = 0;
      for (let ix = 0; ix < AMOUNTX; ix++) {
        for (let iy = 0; iy < AMOUNTY; iy++) {
          posArray[pIdx + 1] =
            (Math.sin((ix + count) * 0.3) * 35) +
            (Math.sin((iy + count) * 0.4) * 35);
          pIdx += 3;
        }
      }
      waveGeometry.attributes.position.needsUpdate = true;

      // 2. Update Neural Nodes & Connection Lines
      const nPos = nodeGeometry.attributes.position.array;
      for (let n = 0; n < nodeCount; n++) {
        nPos[n * 3] += nodeVelocities[n].x;
        nPos[n * 3 + 1] += nodeVelocities[n].y;
        nPos[n * 3 + 2] += nodeVelocities[n].z;

        // Bounce within boundaries
        if (nPos[n * 3] < -600 || nPos[n * 3] > 600) nodeVelocities[n].x *= -1;
        if (nPos[n * 3 + 1] < -100 || nPos[n * 3 + 1] > 450) nodeVelocities[n].y *= -1;
        if (nPos[n * 3 + 2] < -400 || nPos[n * 3 + 2] > 400) nodeVelocities[n].z *= -1;
      }
      nodeGeometry.attributes.position.needsUpdate = true;

      // Connect near nodes
      let lineIndex = 0;
      let colorIndex = 0;
      const lPos = lineGeometry.attributes.position.array;
      const lCol = lineGeometry.attributes.color.array;
      const maxDistance = 190;

      for (let a = 0; a < nodeCount; a++) {
        for (let b = a + 1; b < nodeCount; b++) {
          const dx = nPos[a * 3] - nPos[b * 3];
          const dy = nPos[a * 3 + 1] - nPos[b * 3 + 1];
          const dz = nPos[a * 3 + 2] - nPos[b * 3 + 2];
          const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);

          if (dist < maxDistance) {
            const alpha = 1.0 - (dist / maxDistance);

            lPos[lineIndex++] = nPos[a * 3];
            lPos[lineIndex++] = nPos[a * 3 + 1];
            lPos[lineIndex++] = nPos[a * 3 + 2];

            lPos[lineIndex++] = nPos[b * 3];
            lPos[lineIndex++] = nPos[b * 3 + 1];
            lPos[lineIndex++] = nPos[b * 3 + 2];

            const c = cyan.clone().lerp(blue, alpha);
            for (let k = 0; k < 2; k++) {
              lCol[colorIndex++] = c.r * alpha;
              lCol[colorIndex++] = c.g * alpha;
              lCol[colorIndex++] = c.b * alpha;
            }
          }
        }
      }

      lineGeometry.setDrawRange(0, lineIndex / 3);
      lineGeometry.attributes.position.needsUpdate = true;
      lineGeometry.attributes.color.needsUpdate = true;

      // 3. Rotate 3D Polyhedrons
      icosaMesh.rotation.x += 0.005;
      icosaMesh.rotation.y += 0.008;
      torusMesh.rotation.x -= 0.006;
      torusMesh.rotation.y += 0.007;
      octaMesh.rotation.y += 0.009;
      octaMesh.rotation.z += 0.005;

      // 4. Smooth Camera Easing (Lerp)
      camera.position.x += (targetCameraX - camera.position.x) * 0.04;
      camera.position.y += (targetCameraY - camera.position.y) * 0.04;
      camera.lookAt(0, 40, 0);

      renderer.render(scene, camera);
    }

    animate();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initCyber3DBackground);
  } else {
    initCyber3DBackground();
  }
})();
