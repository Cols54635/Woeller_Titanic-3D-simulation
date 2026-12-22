<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RMS Titanic - Interactive 3D Model</title>
    <!-- Tailwind CSS for crisp, responsive UI overlays -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Google Fonts: Inter & Cinzel for maritime elegance -->
    <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <!-- Three.js r128 & OrbitControls -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
    <style>
        body, html {
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            font-family: 'Inter', sans-serif;
            background-color: #0b1320;
            user-select: none;
        }
        #canvas-container {
            width: 100%;
            height: 100%;
            position: absolute;
            top: 0;
            left: 0;
            z-index: 1;
        }
        .font-maritime {
            font-family: 'Cinzel', serif;
        }
        /* Hotspot Pin Styling */
        .hotspot-pin {
            position: absolute;
            width: 28px;
            height: 28px;
            margin-left: -14px;
            margin-top: -14px;
            border-radius: 50%;
            background: rgba(212, 175, 55, 0.92);
            border: 2px solid #ffffff;
            color: #0f172a;
            font-weight: 700;
            font-size: 13px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 0 15px rgba(212, 175, 55, 0.8);
            transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, opacity 0.3s;
            z-index: 10;
            pointer-events: auto;
        }
        .hotspot-pin:hover {
            transform: scale(1.25);
            background: #ffffff;
            color: #b45309;
        }
        .hotspot-pin::after {
            content: '';
            position: absolute;
            width: 100%;
            height: 100%;
            border-radius: 50%;
            border: 2px solid rgba(212, 175, 55, 0.8);
            animation: pulse-ring 2s infinite;
        }
        @keyframes pulse-ring {
            0% { transform: scale(1); opacity: 0.9; }
            100% { transform: scale(1.9); opacity: 0; }
        }
        /* Custom scrollbar for info panel */
        ::-webkit-scrollbar {
            width: 5px;
        }
        ::-webkit-scrollbar-track {
            background: rgba(15, 23, 42, 0.5);
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(212, 175, 55, 0.5);
            border-radius: 10px;
        }
    </style>
</head>
<body class="text-slate-100">

    <!-- WebGL Canvas Container -->
    <div id="canvas-container"></div>

    <!-- 2D Projected Hotspot Pins Overlay -->
    <div id="hotspots-container" class="absolute inset-0 pointer-events-none overflow-hidden z-10"></div>

    <!-- Top Header & Toggles -->
    <header class="absolute top-0 left-0 right-0 z-20 p-4 sm:p-6 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pointer-events-none">
        <!-- Title Badge -->
        <div class="bg-slate-900/80 backdrop-blur-md border border-amber-500/30 rounded-2xl px-5 py-3 shadow-2xl pointer-events-auto">
            <div class="flex items-center gap-3">
                <div class="w-3 h-3 rounded-full bg-amber-400 animate-pulse"></div>
                <div>
                    <h1 class="font-maritime text-lg sm:text-2xl font-bold tracking-wider text-amber-400">RMS TITANIC</h1>
                    <p class="text-xs text-slate-300 tracking-widest uppercase">Olympic-Class Ocean Liner • 1912</p>
                </div>
            </div>
        </div>

        <!-- Mode Controls -->
        <div class="flex flex-wrap items-center gap-2 sm:gap-3 pointer-events-auto">
            <!-- Sailing Mode Toggle -->
            <button id="btn-sailing" class="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-amber-500 text-slate-950 font-semibold text-xs sm:text-sm shadow-lg hover:bg-amber-400 transition active:scale-95">
                <svg id="icon-sailing" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"></path>
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                </svg>
                <span id="text-sailing">Sailing: ON</span>
            </button>

            <!-- Day / Night Toggle -->
            <button id="btn-lighting" class="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-900/85 backdrop-blur-md border border-slate-700 text-slate-100 font-medium text-xs sm:text-sm shadow-lg hover:border-amber-400/50 transition active:scale-95">
                <span id="icon-lighting">☀️</span>
                <span id="text-lighting">Daylight</span>
            </button>

            <!-- Hotspots Visibility Toggle -->
            <button id="btn-hotspots" class="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-900/85 backdrop-blur-md border border-amber-500/40 text-amber-300 font-medium text-xs sm:text-sm shadow-lg hover:bg-slate-800 transition active:scale-95">
                <span>📍</span>
                <span id="text-hotspots">Pins: ON</span>
            </button>

            <!-- Sink / Reset Ship Button -->
            <button id="btn-sink" class="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-rose-700 to-red-600 border border-rose-400/50 text-white font-semibold text-xs sm:text-sm shadow-lg hover:from-rose-600 hover:to-red-500 transition active:scale-95">
                <span id="icon-sink">⚓</span>
                <span id="text-sink">Sink Ship</span>
            </button>
        </div>
    </header>

    <!-- Sinking Sequence Status Badge & Progress Bar -->
    <div id="sink-status" class="hidden fixed top-24 sm:top-20 left-1/2 -translate-x-1/2 z-30 bg-slate-950/85 backdrop-blur-md border border-rose-500/40 rounded-2xl px-4 py-2.5 shadow-2xl w-72 sm:w-80 pointer-events-none">
        <div class="flex items-center justify-between text-xs mb-1.5">
            <span class="flex items-center gap-2 font-maritime font-bold tracking-wider text-rose-400 uppercase">
                <span class="w-2 h-2 rounded-full bg-rose-500 animate-ping"></span>
                <span id="sink-phase-text">Bow Flooding</span>
            </span>
            <span id="sink-percent-text" class="font-mono text-amber-300">0%</span>
        </div>
        <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
            <div id="sink-progress-bar" class="h-full w-0 bg-gradient-to-r from-amber-500 via-orange-500 to-rose-600 transition-all duration-100"></div>
        </div>
    </div>

    <!-- Historical Fact Card Modal / Drawer -->
    <aside id="fact-card" class="hidden absolute top-28 right-4 sm:right-6 z-30 w-80 sm:w-96 bg-slate-900/90 backdrop-blur-xl border border-amber-500/40 rounded-2xl p-5 shadow-2xl transition-all duration-300 transform translate-y-0">
        <div class="flex justify-between items-start gap-3 mb-2">
            <div>
                <span id="fact-category" class="text-[10px] font-bold uppercase tracking-widest text-amber-400 bg-amber-500/10 px-2.5 py-1 rounded-full border border-amber-500/20">Architecture</span>
                <h2 id="fact-title" class="font-maritime text-lg font-bold text-white mt-2">Title</h2>
            </div>
            <button id="close-fact" class="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white hover:bg-slate-700 transition" aria-label="Close">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
            </button>
        </div>
        <p id="fact-description" class="text-sm text-slate-300 leading-relaxed mt-2"></p>
        <div class="mt-4 pt-3 border-t border-slate-800 flex justify-between items-center text-xs text-slate-400">
            <span id="fact-specs" class="font-mono text-amber-300/90"></span>
            <span>Click canvas to orbit</span>
        </div>
    </aside>

    <!-- Bottom Camera Presets & Navigation Bar -->
    <footer class="absolute bottom-4 left-0 right-0 z-20 px-4 flex flex-col items-center gap-2 pointer-events-none">
        <div class="bg-slate-900/85 backdrop-blur-md border border-slate-700/80 rounded-2xl p-1.5 sm:p-2 shadow-2xl flex flex-wrap justify-center gap-1.5 sm:gap-2 pointer-events-auto max-w-full">
            <button data-preset="full" class="preset-btn px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium bg-amber-500 text-slate-950 shadow transition">
                Full Ship
            </button>
            <button data-preset="bow" class="preset-btn px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition">
                Bow & Forecastle
            </button>
            <button data-preset="bridge" class="preset-btn px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition">
                Bridge & Funnels
            </button>
            <button data-preset="stern" class="preset-btn px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition">
                Stern & Deck
            </button>
            <button data-preset="underwater" class="preset-btn px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition">
                Underwater Hull
            </button>
        </div>
        <p class="text-[11px] text-slate-300/80 bg-slate-950/60 px-3 py-1 rounded-full backdrop-blur-sm hidden sm:block">
            Left Click + Drag: Rotate • Right Click + Drag: Pan • Scroll: Zoom • Click Pins (1–7) for History
        </p>
    </footer>

    <!-- Loading Screen Overlay -->
    <div id="loader" class="fixed inset-0 z-50 bg-slate-950 flex flex-col items-center justify-center transition-opacity duration-700">
        <div class="w-12 h-12 border-4 border-amber-500/30 border-t-amber-400 rounded-full animate-spin mb-4"></div>
        <h2 class="font-maritime text-xl text-amber-400 tracking-widest">CONSTRUCTING RMS TITANIC</h2>
        <p class="text-xs text-slate-400 mt-1">Harland & Wolff Shipyard • Belfast</p>
    </div>

    <script>
        // Global Scene Variables
        let scene, camera, renderer, controls;
        let titanicGroup, bowGroup, sternGroup, oceanMesh, oceanGeo, oceanBaseVertices;
        let propellers = [];
        let funnels = [];
        let lifeboats = [];
        let starField;
        let icebergGroup;
        let smokeParticles = [];
        let bubbleParticles = [];
        let windowMaterials = [];
        let ambientLight, sunLight, hemiLight, moonLight;
        let waveTime = 0;

        // Application State
        const state = {
            sailing: true,
            skyMode: 'day', // 'day' | 'sunset' | 'night'
            isNight: false,
            showHotspots: true,
            isSinking: false,
            hasSunk: false,
            sinkProgress: 0,
            sinkDuration: 24,
            impactHoldTimer: 0,
            impactHoldDuration: 5.0,
            hasDoneImpactHold: false,
            activeHotspot: null,
            clock: new THREE.Clock(),
            cameraTargetPos: new THREE.Vector3(62, 22, 68),
            controlsTargetPos: new THREE.Vector3(0, 5, 0),
            isTransitioningCamera: false
        };

        // Historical Hotspots Data
        const hotspotsData = [
            {
                id: 1,
                title: "Bow & Forecastle",
                category: "Hull & Deck",
                pos: new THREE.Vector3(41, 7.2, 0),
                camPos: new THREE.Vector3(58, 14, 18),
                targetPos: new THREE.Vector3(36, 5, 0),
                specs: "Length: 882 ft 9 in • Anchors: 15.5 tons",
                desc: "Titanic's sharp, towering bow cut cleanly through North Atlantic swells. On the forecastle deck sat the massive steam-powered capstans, cranes, and spare center anchor weighing 15.5 long tons."
            },
            {
                id: 2,
                title: "Navigating Bridge",
                category: "Command",
                pos: new THREE.Vector3(21, 13.8, 0),
                camPos: new THREE.Vector3(34, 18, 22),
                targetPos: new THREE.Vector3(20, 12, 0),
                specs: "Elevation: ~70 ft above waterline",
                desc: "Commanded by Captain Edward J. Smith, the bridge featured overhanging wing cabs for docking visibility, brass engine-order telegraphs, and the wheelhouse steering station."
            },
            {
                id: 3,
                title: "The Four Iconic Funnels",
                category: "Propulsion",
                pos: new THREE.Vector3(4, 21.5, 0),
                camPos: new THREE.Vector3(26, 26, 40),
                targetPos: new THREE.Vector3(2, 14, 0),
                specs: "Height: 62 ft above deck • 24.5 × 19 ft oval",
                desc: "Painted in White Star Buff with black tops, the first three funnels vented coal smoke from 29 boilers. The fourth funnel was a 'dummy' added for symmetry and ventilation of the galleys and smoking room."
            },
            {
                id: 4,
                title: "Grand Staircase Dome",
                category: "First Class",
                pos: new THREE.Vector3(10.5, 14.5, 0),
                camPos: new THREE.Vector3(18, 25, 22),
                targetPos: new THREE.Vector3(10, 12, 0),
                specs: "Wrought Iron & Frosted Glass Skylight",
                desc: "Natural daylight poured through this ornate glass dome onto the carved English oak staircase descending through five decks, crowned by the famous 'Honour and Glory Crowning Time' clock."
            },
            {
                id: 5,
                title: "Boat Deck & Lifeboats",
                category: "Safety",
                pos: new THREE.Vector3(-4, 12.2, 6.2),
                camPos: new THREE.Vector3(-8, 17, 26),
                targetPos: new THREE.Vector3(-4, 11, 4),
                specs: "20 Boats • Capacity: 1,178 people",
                desc: "Titanic carried 16 standard wooden lifeboats and 4 collapsible Engelhardt boats slung on Wellin quadrant davits—exceeding 1912 Board of Trade rules, yet enough for only about half of those aboard."
            },
            {
                id: 6,
                title: "Foremast & Crow's Nest",
                category: "Lookout",
                pos: new THREE.Vector3(31, 22, 0),
                camPos: new THREE.Vector3(46, 26, 20),
                targetPos: new THREE.Vector3(31, 20, 0),
                specs: "Lookout Height: ~95 ft above waterline",
                desc: "Two lookouts kept watch from the crow's nest high on the foremast, equipped with a brass warning bell. The Marconi wireless aerials stretched between the foremast and mainmast."
            },
            {
                id: 7,
                title: "Triple Bronze Propellers",
                category: "Engineering",
                pos: new THREE.Vector3(-41, -3.5, 0),
                camPos: new THREE.Vector3(-56, -4, 18),
                targetPos: new THREE.Vector3(-40, -3.5, 0),
                specs: "Wing: 23.5 ft • Center: 17 ft diameter",
                desc: "Two massive 3-blade wing propellers were driven by reciprocating steam engines, while a central 4-blade turbine propeller used exhaust steam to boost Titanic to a 23-knot top speed."
            }
        ];

        // Camera Preset Definitions
        const cameraPresets = {
            full: { pos: new THREE.Vector3(62, 22, 68), target: new THREE.Vector3(0, 5, 0) },
            bow: { pos: new THREE.Vector3(62, 14, 24), target: new THREE.Vector3(32, 5, 0) },
            bridge: { pos: new THREE.Vector3(24, 22, 34), target: new THREE.Vector3(6, 13, 0) },
            stern: { pos: new THREE.Vector3(-62, 16, 30), target: new THREE.Vector3(-24, 5, 0) },
            underwater: { pos: new THREE.Vector3(-48, -10, 34), target: new THREE.Vector3(-12, -3, 0) }
        };

        /**
         * Initialize Three.js scene, lighting, ocean, Titanic model, and UI events
         */
        function init() {
            const container = document.getElementById('canvas-container');

            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x88b4d8);
            scene.fog = new THREE.FogExp2(0x88b4d8, 0.0042);

            camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.5, 600);
            camera.position.copy(state.cameraTargetPos);

            renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            container.appendChild(renderer.domElement);

            controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.06;
            controls.minDistance = 12;
            controls.maxDistance = 175;
            controls.maxPolarAngle = Math.PI * 0.92; // Allow dipping below waterline
            controls.target.copy(state.controlsTargetPos);

            // Cancel smooth transition if user starts dragging
            controls.addEventListener('start', () => {
                state.isTransitioningCamera = false;
            });

            setupLighting();
            buildStars();
            buildOcean();
            buildIceberg();
            buildTitanic();
            initSmokeParticles();
            initSinkBubbles();
            buildHotspotDOM();
            bindUIEvents();

            window.addEventListener('resize', onWindowResize);

            // Fade out loading screen
            setTimeout(() => {
                const loader = document.getElementById('loader');
                loader.style.opacity = '0';
                setTimeout(() => loader.style.display = 'none', 700);
            }, 400);

            animate();
        }

        function setupLighting() {
            hemiLight = new THREE.HemisphereLight(0xdbeafe, 0x1e3a5f, 0.85);
            scene.add(hemiLight);

            ambientLight = new THREE.AmbientLight(0xffffff, 0.35);
            scene.add(ambientLight);

            sunLight = new THREE.DirectionalLight(0xfff5e0, 1.35);
            sunLight.position.set(70, 85, 55);
            sunLight.castShadow = true;
            sunLight.shadow.mapSize.width = 2048;
            sunLight.shadow.mapSize.height = 2048;
            sunLight.shadow.camera.left = -65;
            sunLight.shadow.camera.right = 65;
            sunLight.shadow.camera.top = 40;
            sunLight.shadow.camera.bottom = -40;
            scene.add(sunLight);

            moonLight = new THREE.DirectionalLight(0x7ca7e8, 0.0);
            moonLight.position.set(-60, 70, -40);
            scene.add(moonLight);
        }

        /**
         * Build a dome of twinkling stars visible in Starlight Night mode
         */
        function buildStars() {
            const starCount = 1400;
            const positions = new Float32Array(starCount * 3);
            for (let i = 0; i < starCount; i++) {
                const r = 180 + Math.random() * 140;
                const theta = Math.random() * Math.PI * 2;
                const phi = Math.random() * Math.PI * 0.46; // Upper hemisphere above horizon
                positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
                positions[i * 3 + 1] = r * Math.cos(phi) + 6;
                positions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
            }
            const starGeo = new THREE.BufferGeometry();
            starGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            const starMat = new THREE.PointsMaterial({
                color: 0xf8fafc,
                size: 1.4,
                sizeAttenuation: true,
                transparent: true,
                opacity: 0,
                depthWrite: false
            });
            starField = new THREE.Points(starGeo, starMat);
            scene.add(starField);
        }

        function buildOcean() {
            oceanGeo = new THREE.PlaneGeometry(420, 420, 84, 84);
            oceanGeo.rotateX(-Math.PI / 2);

            const posAttr = oceanGeo.attributes.position;
            oceanBaseVertices = new Float32Array(posAttr.array.length);
            oceanBaseVertices.set(posAttr.array);

            const oceanMat = new THREE.MeshStandardMaterial({
                color: 0x0c4a6e,
                roughness: 0.25,
                metalness: 0.15,
                flatShading: true,
                transparent: true,
                opacity: 0.88,
                side: THREE.DoubleSide
            });

            oceanMesh = new THREE.Mesh(oceanGeo, oceanMat);
            oceanMesh.receiveShadow = true;
            scene.add(oceanMesh);
        }

        /**
         * Build a jagged, low-poly North Atlantic iceberg that glides into the bow during sinking
         */
        function buildIceberg() {
            icebergGroup = new THREE.Group();

            const matIce = new THREE.MeshStandardMaterial({
                color: 0xe0f2fe,
                roughness: 0.35,
                metalness: 0.1,
                flatShading: true
            });
            const matSubIce = new THREE.MeshStandardMaterial({
                color: 0x38bdf8,
                roughness: 0.45,
                metalness: 0.12,
                flatShading: true,
                transparent: true,
                opacity: 0.85
            });

            // Main towering glacial peak
            const peakMain = new THREE.Mesh(new THREE.ConeGeometry(8.5, 19, 7), matIce);
            peakMain.position.set(0, 7.5, 0);
            peakMain.rotation.y = 0.4;
            peakMain.castShadow = true;
            peakMain.receiveShadow = true;
            icebergGroup.add(peakMain);

            // Secondary jagged spire
            const peakSide = new THREE.Mesh(new THREE.ConeGeometry(5.5, 13, 6), matIce);
            peakSide.position.set(-4.8, 4.8, 2.2);
            peakSide.rotation.z = 0.25;
            peakSide.castShadow = true;
            icebergGroup.add(peakSide);

            // Lower shoulder ledge
            const shoulder = new THREE.Mesh(new THREE.DodecahedronGeometry(6.2, 0), matIce);
            shoulder.position.set(4.5, 2.0, -1.5);
            shoulder.scale.set(1.2, 0.75, 1.0);
            shoulder.castShadow = true;
            icebergGroup.add(shoulder);

            // Massive submerged underwater ice shelf
            const underwaterBase = new THREE.Mesh(new THREE.DodecahedronGeometry(11, 0), matSubIce);
            underwaterBase.position.set(0, -6.5, 0);
            underwaterBase.scale.set(1.3, 0.9, 1.1);
            icebergGroup.add(underwaterBase);

            icebergGroup.position.set(95, -0.5, 12);
            icebergGroup.visible = false;
            scene.add(icebergGroup);
        }

        /**
         * Procedural texture for illuminated cabin portholes & windows
         */
        function createWindowTexture(rows, cols) {
            const canvas = document.createElement('canvas');
            canvas.width = 512;
            canvas.height = 128;
            const ctx = canvas.getContext('2d');
            ctx.fillStyle = '#f8fafc';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            const padX = canvas.width / cols;
            const padY = canvas.height / rows;
            for (let r = 0; r < rows; r++) {
                for (let c = 0; c < cols; c++) {
                    if (Math.random() > 0.12) {
                        ctx.fillStyle = '#fde68a';
                    } else {
                        ctx.fillStyle = '#1e293b';
                    }
                    ctx.fillRect(c * padX + padX * 0.2, r * padY + padY * 0.25, padX * 0.6, padY * 0.5);
                }
            }
            const tex = new THREE.CanvasTexture(canvas);
            tex.wrapS = THREE.RepeatWrapping;
            tex.wrapT = THREE.RepeatWrapping;
            return tex;
        }

        /**
         * Procedural texture for round hull portholes (spread out cleanly)
         */
        function createPortholeTexture(rows, cols) {
            const canvas = document.createElement('canvas');
            canvas.width = 1024;
            canvas.height = 128;
            const ctx = canvas.getContext('2d');
            ctx.fillStyle = '#16191f';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            const stepX = canvas.width / cols;
            const stepY = canvas.height / rows;
            const radius = Math.min(stepX, stepY) * 0.18;

            for (let r = 0; r < rows; r++) {
                for (let c = 0; c < cols; c++) {
                    const cx = c * stepX + stepX * 0.5;
                    const cy = r * stepY + stepY * 0.5;

                    // Outer brass/steel rim
                    ctx.beginPath();
                    ctx.arc(cx, cy, radius * 1.32, 0, Math.PI * 2);
                    ctx.fillStyle = '#64748b';
                    ctx.fill();

                    // Inner round porthole glass (lit via emissiveMap only at night)
                    ctx.beginPath();
                    ctx.arc(cx, cy, radius, 0, Math.PI * 2);
                    ctx.fillStyle = Math.random() > 0.18 ? '#fde68a' : '#0f172a';
                    ctx.fill();
                }
            }
            const tex = new THREE.CanvasTexture(canvas);
            tex.wrapS = THREE.RepeatWrapping;
            tex.wrapT = THREE.RepeatWrapping;
            return tex;
        }

        function buildTitanic() {
            titanicGroup = new THREE.Group();
            scene.add(titanicGroup);

            // Separate bow & stern groups for the breakup sequence (split at x = -11, between 3rd & 4th funnels)
            bowGroup = new THREE.Group();
            sternGroup = new THREE.Group();
            titanicGroup.add(bowGroup);
            titanicGroup.add(sternGroup);

            // Materials
            const matBlackHull = new THREE.MeshStandardMaterial({ color: 0x16191f, roughness: 0.55, metalness: 0.15 });
            const matRedAntiFouling = new THREE.MeshStandardMaterial({ color: 0x8b1e1e, roughness: 0.65, metalness: 0.1 });
            const matWhiteSuper = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.45, metalness: 0.05 });
            const matWoodDeck = new THREE.MeshStandardMaterial({ color: 0xa67c52, roughness: 0.8 });
            const matBuffFunnel = new THREE.MeshStandardMaterial({ color: 0xd4a373, roughness: 0.5, metalness: 0.1 });
            const matGoldStripe = new THREE.MeshStandardMaterial({ color: 0xd4af37, roughness: 0.35, metalness: 0.6 });
            const matBronze = new THREE.MeshStandardMaterial({ color: 0xb8860b, roughness: 0.3, metalness: 0.8 });
            const matSteel = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.4, metalness: 0.6 });

            const winTexA = createWindowTexture(2, 28);
            const matPromenadeWin = new THREE.MeshStandardMaterial({
                map: winTexA,
                emissive: new THREE.Color(0xffb703),
                emissiveMap: winTexA,
                emissiveIntensity: 0.35,
                roughness: 0.3
            });
            windowMaterials.push(matPromenadeWin);

            const domeMat = new THREE.MeshStandardMaterial({
                color: 0xe0f2fe,
                emissive: new THREE.Color(0xfbbf24),
                emissiveIntensity: 0.35,
                roughness: 0.15,
                metalness: 0.2
            });
            windowMaterials.push(domeMat);

            // --- A. HULL (Split into Bow & Stern for Breakup) ---
            const splitX = -11;

            // Bow Hull Shape (from x = splitX to +44)
            const bowHullShape = new THREE.Shape();
            bowHullShape.moveTo(44, 0);
            bowHullShape.quadraticCurveTo(32, 4.9, 16, 5.2);
            bowHullShape.lineTo(splitX, 5.2);
            bowHullShape.lineTo(splitX, -5.2);
            bowHullShape.lineTo(16, -5.2);
            bowHullShape.quadraticCurveTo(32, -4.9, 44, 0);

            // Stern Hull Shape (from x = -44 to splitX)
            const sternHullShape = new THREE.Shape();
            sternHullShape.moveTo(splitX, 5.2);
            sternHullShape.lineTo(-22, 5.2);
            sternHullShape.quadraticCurveTo(-36, 4.8, -44, 0.9);
            sternHullShape.quadraticCurveTo(-45, 0, -44, -0.9);
            sternHullShape.quadraticCurveTo(-36, -4.8, -22, -5.2);
            sternHullShape.lineTo(splitX, -5.2);
            sternHullShape.closePath();

            const redExtrude = { depth: 4.4, bevelEnabled: true, bevelThickness: 0.8, bevelSize: 0.4, bevelSegments: 3 };
            const blackExtrude = { depth: 5.5, bevelEnabled: true, bevelThickness: 0.3, bevelSize: 0.15, bevelSegments: 2 };
            const deckExtrude = { depth: 0.25, bevelEnabled: false };

            function addHullSection(targetGroup, shape) {
                const redGeo = new THREE.ExtrudeGeometry(shape, redExtrude);
                redGeo.rotateX(Math.PI / 2);
                const redHull = new THREE.Mesh(redGeo, matRedAntiFouling);
                redHull.position.y = 0.0;
                redHull.castShadow = true;
                redHull.receiveShadow = true;
                targetGroup.add(redHull);

                const blackGeo = new THREE.ExtrudeGeometry(shape, blackExtrude);
                blackGeo.rotateX(Math.PI / 2);
                const blackHull = new THREE.Mesh(blackGeo, matBlackHull);
                blackHull.position.y = 5.5;
                blackHull.castShadow = true;
                blackHull.receiveShadow = true;
                targetGroup.add(blackHull);

                const deckGeo = new THREE.ExtrudeGeometry(shape, deckExtrude);
                deckGeo.rotateX(Math.PI / 2);
                const mainDeck = new THREE.Mesh(deckGeo, matWoodDeck);
                mainDeck.position.y = 5.85;
                mainDeck.receiveShadow = true;
                targetGroup.add(mainDeck);
            }

            addHullSection(bowGroup, bowHullShape);
            addHullSection(sternGroup, sternHullShape);

            // Thin gold sheer stripe trimmed to the straight midship sides (no bow/stern overhang)
            const bowStripe = new THREE.Mesh(new THREE.BoxGeometry(27, 0.22, 10.65), matGoldStripe);
            bowStripe.position.set(2.5, 5.1, 0);
            bowGroup.add(bowStripe);

            const sternStripe = new THREE.Mesh(new THREE.BoxGeometry(11, 0.22, 10.65), matGoldStripe);
            sternStripe.position.set(-16.5, 5.1, 0);
            sternGroup.add(sternStripe);

            // Round hull portholes along the black upper hull (spread out; glow only in Starlight Night)
            const portholeTex = createPortholeTexture(2, 14);
            const matHullPortholes = new THREE.MeshStandardMaterial({
                color: 0xffffff,
                map: portholeTex,
                emissive: new THREE.Color(0xffc947),
                emissiveMap: portholeTex,
                emissiveIntensity: 0.0,
                roughness: 0.35,
                metalness: 0.2
            });
            windowMaterials.push(matHullPortholes);

            const bowHullWin = new THREE.Mesh(new THREE.BoxGeometry(26.5, 3.3, 10.78), matHullPortholes);
            bowHullWin.position.set(2.5, 2.9, 0);
            bowGroup.add(bowHullWin);

            const sternHullWin = new THREE.Mesh(new THREE.BoxGeometry(10.8, 3.3, 10.78), matHullPortholes);
            sternHullWin.position.set(-16.5, 2.9, 0);
            sternGroup.add(sternHullWin);

            // Forecastle (Bow raised deck) contoured to the curved hull shape so no blocks stick out
            const forecastleShape = new THREE.Shape();
            forecastleShape.moveTo(43.4, 0);
            forecastleShape.quadraticCurveTo(34, 3.9, 24, 4.75);
            forecastleShape.lineTo(24, -4.75);
            forecastleShape.quadraticCurveTo(34, -3.9, 43.4, 0);

            const fcBlackGeo = new THREE.ExtrudeGeometry(forecastleShape, { depth: 1.65, bevelEnabled: false });
            fcBlackGeo.rotateX(Math.PI / 2);
            const forecastle = new THREE.Mesh(fcBlackGeo, matBlackHull);
            forecastle.position.y = 7.45;
            forecastle.castShadow = true;
            bowGroup.add(forecastle);

            const fcDeckGeo = new THREE.ExtrudeGeometry(forecastleShape, { depth: 0.2, bevelEnabled: false });
            fcDeckGeo.rotateX(Math.PI / 2);
            const forecastleDeck = new THREE.Mesh(fcDeckGeo, matWoodDeck);
            forecastleDeck.position.y = 7.62;
            bowGroup.add(forecastleDeck);

            // Poop Deck (Stern raised deck) contoured to match the curved stern
            const poopShape = new THREE.Shape();
            poopShape.moveTo(-27.5, 4.7);
            poopShape.quadraticCurveTo(-36, 4.2, -43.2, 0.8);
            poopShape.quadraticCurveTo(-44.0, 0, -43.2, -0.8);
            poopShape.quadraticCurveTo(-36, -4.2, -27.5, -4.7);
            poopShape.closePath();

            const poopBlackGeo = new THREE.ExtrudeGeometry(poopShape, { depth: 1.6, bevelEnabled: false });
            poopBlackGeo.rotateX(Math.PI / 2);
            const poopDeck = new THREE.Mesh(poopBlackGeo, matBlackHull);
            poopDeck.position.y = 7.35;
            poopDeck.castShadow = true;
            sternGroup.add(poopDeck);

            const poopDeckGeo = new THREE.ExtrudeGeometry(poopShape, { depth: 0.2, bevelEnabled: false });
            poopDeckGeo.rotateX(Math.PI / 2);
            const poopWood = new THREE.Mesh(poopDeckGeo, matWoodDeck);
            poopWood.position.y = 7.52;
            sternGroup.add(poopWood);

            // --- B. MULTI-TIER WHITE SUPERSTRUCTURE (Split at x = -11) ---
            // Bow Superstructure
            const bowBDeck = new THREE.Mesh(new THREE.BoxGeometry(33.5, 2.3, 9.6), matWhiteSuper);
            bowBDeck.position.set(5.75, 6.9, 0);
            bowBDeck.castShadow = true;
            bowBDeck.receiveShadow = true;
            bowGroup.add(bowBDeck);

            const bowBWin = new THREE.Mesh(new THREE.BoxGeometry(32.5, 1.4, 9.75), matPromenadeWin);
            bowBWin.position.set(5.75, 7.1, 0);
            bowGroup.add(bowBWin);

            const bowADeck = new THREE.Mesh(new THREE.BoxGeometry(33, 2.2, 9.1), matWhiteSuper);
            bowADeck.position.set(5.5, 9.15, 0);
            bowADeck.castShadow = true;
            bowADeck.receiveShadow = true;
            bowGroup.add(bowADeck);

            const bowAWin = new THREE.Mesh(new THREE.BoxGeometry(32, 1.25, 9.25), matPromenadeWin);
            bowAWin.position.set(5.5, 9.25, 0);
            bowGroup.add(bowAWin);

            const bowBoatDeck = new THREE.Mesh(new THREE.BoxGeometry(33.6, 0.35, 9.5), matWoodDeck);
            bowBoatDeck.position.set(5.8, 10.4, 0);
            bowBoatDeck.receiveShadow = true;
            bowGroup.add(bowBoatDeck);

            const bowDeckHouse = new THREE.Mesh(new THREE.BoxGeometry(30, 1.9, 6.4), matWhiteSuper);
            bowDeckHouse.position.set(4, 11.4, 0);
            bowDeckHouse.castShadow = true;
            bowGroup.add(bowDeckHouse);

            // Stern Superstructure
            const sternBDeck = new THREE.Mesh(new THREE.BoxGeometry(14.5, 2.3, 9.6), matWhiteSuper);
            sternBDeck.position.set(-18.25, 6.9, 0);
            sternBDeck.castShadow = true;
            sternBDeck.receiveShadow = true;
            sternGroup.add(sternBDeck);

            const sternBWin = new THREE.Mesh(new THREE.BoxGeometry(13.5, 1.4, 9.75), matPromenadeWin);
            sternBWin.position.set(-18.25, 7.1, 0);
            sternGroup.add(sternBWin);

            const sternADeck = new THREE.Mesh(new THREE.BoxGeometry(13, 2.2, 9.1), matWhiteSuper);
            sternADeck.position.set(-17.5, 9.15, 0);
            sternADeck.castShadow = true;
            sternADeck.receiveShadow = true;
            sternGroup.add(sternADeck);

            const sternAWin = new THREE.Mesh(new THREE.BoxGeometry(12, 1.25, 9.25), matPromenadeWin);
            sternAWin.position.set(-17.5, 9.25, 0);
            sternGroup.add(sternAWin);

            const sternBoatDeck = new THREE.Mesh(new THREE.BoxGeometry(13.6, 0.35, 9.5), matWoodDeck);
            sternBoatDeck.position.set(-17.8, 10.4, 0);
            sternBoatDeck.receiveShadow = true;
            sternGroup.add(sternBoatDeck);

            const sternDeckHouse = new THREE.Mesh(new THREE.BoxGeometry(6, 1.9, 6.4), matWhiteSuper);
            sternDeckHouse.position.set(-14, 11.4, 0);
            sternDeckHouse.castShadow = true;
            sternGroup.add(sternDeckHouse);

            // --- C. NAVIGATING BRIDGE & WING CABS ---
            const bridge = new THREE.Mesh(new THREE.BoxGeometry(3.2, 2.0, 10.8), matWhiteSuper);
            bridge.position.set(20.5, 11.8, 0);
            bridge.castShadow = true;
            bowGroup.add(bridge);

            const wheelhouse = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.8, 5.2), matWhiteSuper);
            wheelhouse.position.set(20.5, 12.6, 0);
            bowGroup.add(wheelhouse);

            // Grand Staircase Glass Dome
            const domeGeo = new THREE.SphereGeometry(2.1, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2);
            const dome = new THREE.Mesh(domeGeo, domeMat);
            dome.position.set(10.5, 12.35, 0);
            dome.scale.set(1.3, 0.7, 1.0);
            bowGroup.add(dome);

            // --- D. FOUR ICONIC WHITE STAR BUFF FUNNELS ---
            const funnelPositions = [14, 4, -6, -16];
            funnelPositions.forEach((fx, idx) => {
                const funnelGroup = new THREE.Group();
                funnelGroup.position.set(fx, 12.2, 0);
                // Historically raked aft by ~9.5 degrees
                funnelGroup.rotation.z = 0.16;

                // Lower Buff cylinder (oval cross-section)
                const buffGeo = new THREE.CylinderGeometry(1.75, 1.9, 7.6, 20);
                const buffMesh = new THREE.Mesh(buffGeo, matBuffFunnel);
                buffMesh.scale.set(1.22, 1, 0.92);
                buffMesh.position.y = 3.8;
                buffMesh.castShadow = true;
                funnelGroup.add(buffMesh);

                // Black Top Band
                const capGeo = new THREE.CylinderGeometry(1.72, 1.75, 2.3, 20);
                const capMesh = new THREE.Mesh(capGeo, matBlackHull);
                capMesh.scale.set(1.22, 1, 0.92);
                capMesh.position.y = 8.75;
                capMesh.castShadow = true;
                funnelGroup.add(capMesh);

                // Steam Whistle Pipe
                const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 9.2, 8), matSteel);
                pipe.position.set(2.05, 4.4, 0);
                funnelGroup.add(pipe);

                if (fx >= splitX) {
                    bowGroup.add(funnelGroup);
                } else {
                    sternGroup.add(funnelGroup);
                }
                funnels.push({
                    group: funnelGroup,
                    basePos: funnelGroup.position.clone(),
                    baseRotZ: 0.16,
                    collapseProgress: 0,
                    isCollapsing: false,
                    fallDirX: idx % 2 === 0 ? 1 : -1
                });
            });

            // --- E. 16 LIFEBOATS ALONG BOAT DECK (8 per side) ---
            const boatGeo = new THREE.BoxGeometry(2.6, 0.65, 0.85);
            const boatXs = [15, 11.4, 7.8, 4.2, -5.5, -9.1, -12.7, -16.3];
            boatXs.forEach((bx, rowIdx) => {
                const targetGroup = bx >= splitX ? bowGroup : sternGroup;
                [-4.25, 4.25].forEach(bz => {
                    const boat = new THREE.Group();
                    boat.position.set(bx, 11.2, bz);

                    const hullMesh = new THREE.Mesh(boatGeo, matWhiteSuper);
                    hullMesh.castShadow = true;
                    boat.add(hullMesh);

                    // Canvas cover tint
                    const cover = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.2, 0.72), matWoodDeck);
                    cover.position.set(0, 0.35, 0);
                    boat.add(cover);

                    targetGroup.add(boat);

                    // Launch selected lifeboats outward during the sinking sequence
                    const shouldLaunch = rowIdx % 2 === 0;
                    const launchSide = bz > 0 ? 1 : -1;
                    // Create two lowering rope lines (bow & stern) visible while the boat is lowered
                    const ropeMat = new THREE.LineBasicMaterial({ color: 0xe2d2b5, transparent: true, opacity: 0.9 });
                    const ropeGeo = new THREE.BufferGeometry().setFromPoints([
                        new THREE.Vector3(-0.95, 0, 0), new THREE.Vector3(-0.95, 1, 0),
                        new THREE.Vector3(0.95, 0, 0), new THREE.Vector3(0.95, 1, 0)
                    ]);
                    const ropes = new THREE.LineSegments(ropeGeo, ropeMat);
                    ropes.visible = false;
                    scene.add(ropes);

                    lifeboats.push({
                        mesh: boat,
                        parentGroup: targetGroup,
                        basePos: boat.position.clone(),
                        shouldLaunch,
                        launchStart: 0.14 + (rowIdx / boatXs.length) * 0.24,
                        launchSide,
                        driftDist: 16 + Math.random() * 20,
                        driftX: (Math.random() - 0.5) * 14,
                        phase: Math.random() * Math.PI * 2,
                        launchedToScene: false,
                        ropes
                    });
                });
            });

            // --- E2. 2 COLLAPSIBLE ENGELHARDT LIFEBOATS BY THE FIRST FUNNEL ---
            const collapsibleGeo = new THREE.BoxGeometry(2.3, 0.34, 0.8);
            [-2.4, 2.4].forEach((cz, cIdx) => {
                const cBoat = new THREE.Group();
                cBoat.position.set(16.8, 12.52, cz);

                // Flatter wood-and-canvas collapsible hull
                const cHull = new THREE.Mesh(collapsibleGeo, matWoodDeck);
                cHull.castShadow = true;
                cBoat.add(cHull);

                const cRim = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.14, 0.72), matWhiteSuper);
                cRim.position.set(0, 0.2, 0);
                cBoat.add(cRim);

                bowGroup.add(cBoat);

                const launchSide = cz > 0 ? 1 : -1;
                const ropeMat = new THREE.LineBasicMaterial({ color: 0xe2d2b5, transparent: true, opacity: 0.9 });
                const ropeGeo = new THREE.BufferGeometry().setFromPoints([
                    new THREE.Vector3(-0.85, 0, 0), new THREE.Vector3(-0.85, 1, 0),
                    new THREE.Vector3(0.85, 0, 0), new THREE.Vector3(0.85, 1, 0)
                ]);
                const ropes = new THREE.LineSegments(ropeGeo, ropeMat);
                ropes.visible = false;
                scene.add(ropes);

                lifeboats.push({
                    mesh: cBoat,
                    parentGroup: bowGroup,
                    basePos: cBoat.position.clone(),
                    shouldLaunch: true,
                    launchStart: 0.40 + cIdx * 0.04,
                    launchSide,
                    driftDist: 14 + Math.random() * 16,
                    driftX: (Math.random() - 0.5) * 10,
                    phase: Math.random() * Math.PI * 2,
                    launchedToScene: false,
                    ropes
                });
            });

            // --- F. FOREMAST (with Crow's Nest) & MAINMAST ---
            const mastGeo = new THREE.CylinderGeometry(0.22, 0.42, 24, 10);
            const foremast = new THREE.Mesh(mastGeo, matBuffFunnel);
            foremast.position.set(31, 18.5, 0);
            foremast.rotation.z = 0.14;
            foremast.castShadow = true;
            bowGroup.add(foremast);

            // Crow's Nest
            const crowsNest = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.65, 1.3, 12), matWhiteSuper);
            crowsNest.position.set(31.2, 21.5, 0);
            bowGroup.add(crowsNest);

            const mainmast = new THREE.Mesh(mastGeo, matBuffFunnel);
            mainmast.position.set(-29, 18.5, 0);
            mainmast.rotation.z = 0.14;
            mainmast.castShadow = true;
            sternGroup.add(mainmast);

            // Marconi Wireless Aerial Cables (attached to bowGroup)
            const wireMat = new THREE.LineBasicMaterial({ color: 0x334155, transparent: true, opacity: 0.65 });
            const wireGeo = new THREE.BufferGeometry().setFromPoints([
                new THREE.Vector3(29.3, 30.2, 0),
                new THREE.Vector3(-30.7, 30.2, 0)
            ]);
            bowGroup.add(new THREE.Line(wireGeo, wireMat));

            // --- G. TRIPLE PROPELLERS & RUDDER ---
            buildPropellersAndRudder(matBronze, matRedAntiFouling);
        }

        function buildPropellersAndRudder(matBronze, matRedAntiFouling) {
            // Streamlined Rudder
            const rudder = new THREE.Mesh(new THREE.BoxGeometry(2.8, 5.2, 0.45), matRedAntiFouling);
            rudder.position.set(-44.6, -2.5, 0);
            sternGroup.add(rudder);

            // Helper to build a multi-blade propeller
            function createPropeller(blades, radius, pos, dir) {
                const group = new THREE.Group();
                group.position.copy(pos);

                const hub = new THREE.Mesh(new THREE.ConeGeometry(0.55, 1.6, 12), matBronze);
                hub.rotation.z = Math.PI / 2;
                group.add(hub);

                for (let i = 0; i < blades; i++) {
                    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.18, radius, 0.72), matBronze);
                    const angle = (i / blades) * Math.PI * 2;
                    blade.position.y = Math.cos(angle) * (radius * 0.52);
                    blade.position.z = Math.sin(angle) * (radius * 0.52);
                    blade.rotation.x = angle;
                    blade.rotation.y = 0.35;
                    group.add(blade);
                }

                sternGroup.add(group);
                propellers.push({ mesh: group, dir });
            }

            // Two 3-blade wing propellers & one 4-blade central turbine propeller
            createPropeller(3, 2.2, new THREE.Vector3(-39.5, -3.2, 2.6), 1);
            createPropeller(3, 2.2, new THREE.Vector3(-39.5, -3.2, -2.6), -1);
            createPropeller(4, 1.6, new THREE.Vector3(-42.2, -3.5, 0), 1);
        }

        /**
         * Coal smoke sprites emitted ONLY from the first three funnels
         * (The 4th funnel was historically a dummy ventilation funnel)
         */
        function initSmokeParticles() {
            const canvas = document.createElement('canvas');
            canvas.width = 64;
            canvas.height = 64;
            const ctx = canvas.getContext('2d');
            const grad = ctx.createRadialGradient(32, 32, 4, 32, 32, 30);
            grad.addColorStop(0, 'rgba(60, 65, 72, 0.75)');
            grad.addColorStop(0.5, 'rgba(90, 95, 105, 0.38)');
            grad.addColorStop(1, 'rgba(90, 95, 105, 0)');
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, 64, 64);
            const smokeTex = new THREE.CanvasTexture(canvas);

            const activeFunnels = [14, 4, -6];
            activeFunnels.forEach(fx => {
                for (let i = 0; i < 16; i++) {
                    const mat = new THREE.SpriteMaterial({
                        map: smokeTex,
                        transparent: true,
                        depthWrite: false,
                        opacity: 0.45
                    });
                    const sprite = new THREE.Sprite(mat);
                    bowGroup.add(sprite);
                    smokeParticles.push({
                        sprite,
                        origin: new THREE.Vector3(fx - 1.5, 22.3, 0),
                        age: Math.random(),
                        speed: 0.22 + Math.random() * 0.14,
                        driftZ: (Math.random() - 0.5) * 1.4
                    });
                }
            });
        }

        /**
         * Lightweight rising water spray / bubble particles around the sinking bow & hull
         */
        function initSinkBubbles() {
            const canvas = document.createElement('canvas');
            canvas.width = 32;
            canvas.height = 32;
            const ctx = canvas.getContext('2d');
            const grad = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
            grad.addColorStop(0, 'rgba(235, 248, 255, 0.9)');
            grad.addColorStop(0.55, 'rgba(186, 230, 253, 0.45)');
            grad.addColorStop(1, 'rgba(186, 230, 253, 0)');
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, 32, 32);
            const bubbleTex = new THREE.CanvasTexture(canvas);

            for (let i = 0; i < 42; i++) {
                const mat = new THREE.SpriteMaterial({
                    map: bubbleTex,
                    transparent: true,
                    depthWrite: false,
                    opacity: 0
                });
                const sprite = new THREE.Sprite(mat);
                sprite.visible = false;
                scene.add(sprite);

                bubbleParticles.push({
                    sprite,
                    x: (Math.random() - 0.15) * 86,
                    z: (Math.random() - 0.5) * 18,
                    y: -2 + Math.random() * 6,
                    speedY: 1.8 + Math.random() * 3.2,
                    scale: 1.0 + Math.random() * 2.8,
                    phase: Math.random() * Math.PI * 2
                });
            }
        }

        function buildHotspotDOM() {
            const container = document.getElementById('hotspots-container');
            hotspotsData.forEach(spot => {
                const pin = document.createElement('button');
                pin.className = 'hotspot-pin';
                pin.id = `hotspot-${spot.id}`;
                pin.textContent = spot.id;
                pin.setAttribute('aria-label', spot.title);
                pin.addEventListener('click', (e) => {
                    e.stopPropagation();
                    focusHotspot(spot);
                });
                container.appendChild(pin);
            });
        }

        function focusHotspot(spot) {
            state.activeHotspot = spot;
            state.cameraTargetPos.copy(spot.camPos);
            state.controlsTargetPos.copy(spot.targetPos);
            state.isTransitioningCamera = true;

            document.getElementById('fact-category').textContent = spot.category;
            document.getElementById('fact-title').textContent = spot.title;
            document.getElementById('fact-description').textContent = spot.desc;
            document.getElementById('fact-specs').textContent = spot.specs;
            document.getElementById('fact-card').classList.remove('hidden');
        }

        function bindUIEvents() {
            // Sailing Mode Toggle
            const btnSailing = document.getElementById('btn-sailing');
            const textSailing = document.getElementById('text-sailing');
            btnSailing.addEventListener('click', () => {
                state.sailing = !state.sailing;
                textSailing.textContent = state.sailing ? 'Sailing: ON' : 'Sailing: OFF';
                if (state.sailing) {
                    btnSailing.classList.remove('bg-slate-800', 'text-slate-300');
                    btnSailing.classList.add('bg-amber-500', 'text-slate-950');
                } else {
                    btnSailing.classList.remove('bg-amber-500', 'text-slate-950');
                    btnSailing.classList.add('bg-slate-800', 'text-slate-300');
                }
                updateWindowGlow();
            });

            // Sky / Lighting Mode Cycle (Daylight -> Red Sunset -> Starlight Night)
            const btnLighting = document.getElementById('btn-lighting');
            const iconLighting = document.getElementById('icon-lighting');
            const textLighting = document.getElementById('text-lighting');
            btnLighting.addEventListener('click', () => {
                if (state.skyMode === 'day') {
                    state.skyMode = 'sunset';
                    state.isNight = false;
                    scene.background.setHex(0xb84a39);
                    scene.fog.color.setHex(0xc85a3a);
                    sunLight.color.setHex(0xff6b35);
                    sunLight.position.set(110, 18, -35);
                    sunLight.intensity = 1.65;
                    moonLight.intensity = 0.25;
                    hemiLight.color.setHex(0xff9a76);
                    hemiLight.groundColor.setHex(0x3b1d2e);
                    hemiLight.intensity = 0.7;
                    ambientLight.intensity = 0.28;
                    oceanMesh.material.color.setHex(0x3b1f2b);
                    if (starField) starField.material.opacity = 0.22;
                    iconLighting.textContent = '🌅';
                    textLighting.textContent = 'Red Sunset';
                } else if (state.skyMode === 'sunset') {
                    state.skyMode = 'night';
                    state.isNight = true;
                    scene.background.setHex(0x050b18);
                    scene.fog.color.setHex(0x050b18);
                    sunLight.color.setHex(0xfff5e0);
                    sunLight.position.set(70, 85, 55);
                    sunLight.intensity = 0.08;
                    moonLight.intensity = 0.65;
                    hemiLight.color.setHex(0xdbeafe);
                    hemiLight.groundColor.setHex(0x1e3a5f);
                    hemiLight.intensity = 0.25;
                    ambientLight.intensity = 0.12;
                    oceanMesh.material.color.setHex(0x041d30);
                    if (starField) starField.material.opacity = 0.9;
                    iconLighting.textContent = '🌙';
                    textLighting.textContent = 'Starlight Night';
                } else {
                    state.skyMode = 'day';
                    state.isNight = false;
                    scene.background.setHex(0x88b4d8);
                    scene.fog.color.setHex(0x88b4d8);
                    sunLight.color.setHex(0xfff5e0);
                    sunLight.position.set(70, 85, 55);
                    sunLight.intensity = 1.35;
                    moonLight.intensity = 0.0;
                    hemiLight.color.setHex(0xdbeafe);
                    hemiLight.groundColor.setHex(0x1e3a5f);
                    hemiLight.intensity = 0.85;
                    ambientLight.intensity = 0.35;
                    oceanMesh.material.color.setHex(0x0c4a6e);
                    if (starField) starField.material.opacity = 0;
                    iconLighting.textContent = '☀️';
                    textLighting.textContent = 'Daylight';
                }
                updateWindowGlow();
            });

            // Hotspots Visibility Toggle
            const btnHotspots = document.getElementById('btn-hotspots');
            const textHotspots = document.getElementById('text-hotspots');
            const hotspotsContainer = document.getElementById('hotspots-container');
            btnHotspots.addEventListener('click', () => {
                state.showHotspots = !state.showHotspots;
                textHotspots.textContent = state.showHotspots ? 'Pins: ON' : 'Pins: OFF';
                hotspotsContainer.style.opacity = state.showHotspots ? '1' : '0';
                hotspotsContainer.style.pointerEvents = state.showHotspots ? 'auto' : 'none';
            });

            // Sink / Reset Ship Button
            const btnSink = document.getElementById('btn-sink');
            const iconSink = document.getElementById('icon-sink');
            const textSink = document.getElementById('text-sink');
            const sinkStatus = document.getElementById('sink-status');
            btnSink.addEventListener('click', () => {
                if (!state.isSinking && !state.hasSunk) {
                    state.isSinking = true;
                    state.hasSunk = false;
                    state.sinkProgress = 0;

                    iconSink.textContent = '🔄';
                    textSink.textContent = 'Reset Ship';
                    btnSink.classList.remove('from-rose-700', 'to-red-600', 'hover:from-rose-600', 'hover:to-red-500', 'border-rose-400/50');
                    btnSink.classList.add('from-amber-600', 'to-amber-500', 'hover:from-amber-500', 'hover:to-amber-400', 'border-amber-300/60', 'text-slate-950');
                    sinkStatus.classList.remove('hidden');

                    if (icebergGroup) {
                        icebergGroup.visible = true;
                        icebergGroup.position.set(95, -0.5, 11.5);
                    }

                    bubbleParticles.forEach(b => {
                        b.sprite.visible = true;
                        b.y = -2 + Math.random() * 5;
                    });
                } else {
                    resetShip();
                }
            });

            // Close Historical Fact Card
            document.getElementById('close-fact').addEventListener('click', () => {
                document.getElementById('fact-card').classList.add('hidden');
                state.activeHotspot = null;
            });

            // Camera Preset Buttons
            const presetBtns = document.querySelectorAll('.preset-btn');
            presetBtns.forEach(btn => {
                btn.addEventListener('click', () => {
                    const key = btn.getAttribute('data-preset');
                    const preset = cameraPresets[key];
                    if (preset) {
                        state.cameraTargetPos.copy(preset.pos);
                        state.controlsTargetPos.copy(preset.target);
                        state.isTransitioningCamera = true;
                    }
                    presetBtns.forEach(b => {
                        b.classList.remove('bg-amber-500', 'text-slate-950', 'shadow');
                        b.classList.add('text-slate-300', 'hover:bg-slate-800', 'hover:text-white');
                    });
                    btn.classList.add('bg-amber-500', 'text-slate-950', 'shadow');
                    btn.classList.remove('text-slate-300', 'hover:bg-slate-800', 'hover:text-white');
                });
            });
        }

        function updateWindowGlow() {
            let intensity = 0.0;
            if (state.skyMode === 'night') {
                intensity = state.sailing ? 1.55 : 1.15;
            } else if (state.skyMode === 'sunset') {
                intensity = state.sailing ? 0.65 : 0.4;
            } else {
                intensity = 0.0;
            }
            windowMaterials.forEach(mat => {
                mat.emissiveIntensity = intensity;
            });
        }

        function resetShip() {
            state.isSinking = false;
            state.hasSunk = false;
            state.sinkProgress = 0;
            state.impactHoldTimer = 0;
            state.hasDoneImpactHold = false;

            titanicGroup.position.set(0, 0, 0);
            titanicGroup.rotation.set(0, 0, 0);
            if (bowGroup) {
                bowGroup.position.set(0, 0, 0);
                bowGroup.rotation.set(0, 0, 0);
            }
            if (sternGroup) {
                sternGroup.position.set(0, 0, 0);
                sternGroup.rotation.set(0, 0, 0);
            }

            // Reset funnels back to upright position
            funnels.forEach(f => {
                f.group.position.copy(f.basePos);
                f.group.rotation.set(0, 0, f.baseRotZ);
                f.collapseProgress = 0;
                f.isCollapsing = false;
            });

            // Reattach & reset all lifeboats onto the boat deck
            lifeboats.forEach(lb => {
                if (lb.launchedToScene) {
                    scene.remove(lb.mesh);
                    lb.parentGroup.add(lb.mesh);
                    lb.launchedToScene = false;
                }
                lb.mesh.position.copy(lb.basePos);
                lb.mesh.rotation.set(0, 0, 0);
                if (lb.ropes) lb.ropes.visible = false;
            });

            const btnSink = document.getElementById('btn-sink');
            const iconSink = document.getElementById('icon-sink');
            const textSink = document.getElementById('text-sink');
            const sinkStatus = document.getElementById('sink-status');

            iconSink.textContent = '⚓';
            textSink.textContent = 'Sink Ship';
            btnSink.classList.add('from-rose-700', 'to-red-600', 'hover:from-rose-600', 'hover:to-red-500', 'border-rose-400/50');
            btnSink.classList.remove('from-amber-600', 'to-amber-500', 'hover:from-amber-500', 'hover:to-amber-400', 'border-amber-300/60', 'text-slate-950');
            sinkStatus.classList.add('hidden');

            document.getElementById('sink-progress-bar').style.width = '0%';
            document.getElementById('sink-percent-text').textContent = '0%';
            document.getElementById('sink-phase-text').textContent = 'Iceberg Ahead!';

            if (icebergGroup) {
                icebergGroup.visible = false;
                icebergGroup.position.set(95, -0.5, 11.5);
            }

            bubbleParticles.forEach(b => {
                b.sprite.visible = false;
                b.sprite.material.opacity = 0;
            });

            updateWindowGlow();
        }

        function updateSinkingSequence(delta) {
            if (!state.isSinking && !state.hasSunk) return;

            if (state.isSinking) {
                // Pause for 5 seconds right after the iceberg hits before starting the sink
                if (!state.hasDoneImpactHold && state.sinkProgress >= 0.12) {
                    state.sinkProgress = 0.12;
                    state.impactHoldTimer += delta;
                    if (state.impactHoldTimer >= state.impactHoldDuration) {
                        state.hasDoneImpactHold = true;
                    }
                } else {
                    state.sinkProgress = Math.min(1, state.sinkProgress + delta / state.sinkDuration);
                }
            }

            const p = state.sinkProgress;
            const phaseEl = document.getElementById('sink-phase-text');
            const pctEl = document.getElementById('sink-percent-text');
            const barEl = document.getElementById('sink-progress-bar');

            pctEl.textContent = `${Math.round(p * 100)}%`;
            barEl.style.width = `${p * 100}%`;

            // Animate the iceberg approaching the bow, gliding completely past the hull, then drifting away
            if (icebergGroup) {
                icebergGroup.visible = true;
                if (p < 0.12) {
                    // Iceberg approaches the bow
                    const u = p / 0.12;
                    icebergGroup.position.x = THREE.MathUtils.lerp(95, 42, u);
                    icebergGroup.position.z = THREE.MathUtils.lerp(11.5, 7.6, u);
                } else if (state.isSinking && !state.hasDoneImpactHold) {
                    // Glides completely clear past the stern during the 5-second pause
                    const u = state.impactHoldTimer / state.impactHoldDuration;
                    icebergGroup.position.x = THREE.MathUtils.lerp(42, -58, u);
                    icebergGroup.position.z = THREE.MathUtils.lerp(7.6, 15.0, u);
                } else {
                    // Drifts far away aft as the ship begins to sink
                    const u = Math.min(1, (p - 0.12) / 0.65);
                    icebergGroup.position.x = THREE.MathUtils.lerp(-58, -145, u);
                    icebergGroup.position.z = THREE.MathUtils.lerp(15.0, 25.0, u);
                }
                icebergGroup.position.y = -0.5 + Math.sin(waveTime * 0.7) * 0.25;
                icebergGroup.rotation.z = Math.sin(waveTime * 0.5) * 0.02;
            }

            let targetY = 0;
            let pitchZ = 0;
            let listX = 0;
            let impactShake = 0;

            if (p < 0.12) {
                phaseEl.textContent = 'Iceberg Ahead!';
                targetY = Math.sin(waveTime * 0.95) * 0.2;
                pitchZ = 0;
                listX = 0;
                bowGroup.position.set(0, 0, 0);
                bowGroup.rotation.set(0, 0, 0);
                sternGroup.position.set(0, 0, 0);
                sternGroup.rotation.set(0, 0, 0);
            } else if (state.isSinking && !state.hasDoneImpactHold) {
                const remaining = Math.ceil(Math.max(0, state.impactHoldDuration - state.impactHoldTimer));
                phaseEl.textContent = `Clearing Iceberg... Sinking in ${remaining}s`;
                targetY = Math.sin(waveTime * 0.95) * 0.2;
                pitchZ = 0;
                listX = 0;
                if (state.impactHoldTimer < 1.2) {
                    const s = 1 - state.impactHoldTimer / 1.2;
                    impactShake = Math.sin(state.impactHoldTimer * 35) * 0.03 * s;
                }
                bowGroup.position.set(0, 0, 0);
                bowGroup.rotation.set(0, 0, 0);
                sternGroup.position.set(0, 0, 0);
                sternGroup.rotation.set(0, 0, 0);
            } else if (p < 0.30) {
                phaseEl.textContent = 'Bow Flooding';
                const u = (p - 0.12) / 0.18;
                targetY = -u * 3.8;
                pitchZ = -u * 0.16;
                listX = Math.sin(u * Math.PI * 0.5) * 0.05;
                bowGroup.position.set(0, 0, 0);
                bowGroup.rotation.set(0, 0, 0);
                sternGroup.position.set(0, 0, 0);
                sternGroup.rotation.set(0, 0, 0);
            } else if (p < 0.55) {
                phaseEl.textContent = 'Bridge Submerged';
                const u = (p - 0.30) / 0.25;
                targetY = -3.8 - u * 4.2;
                pitchZ = -0.16 - u * 0.18;
                listX = 0.05 + u * 0.04;
                bowGroup.position.set(0, 0, 0);
                bowGroup.rotation.set(0, 0, 0);
                sternGroup.position.set(0, 0, 0);
                sternGroup.rotation.set(0, 0, 0);
            } else if (p < 0.72) {
                phaseEl.textContent = 'Hull Breaking in Two!';
                const u = (p - 0.55) / 0.17;
                targetY = -8.0 - u * 2.5;
                pitchZ = -0.34;
                listX = 0.09 * (1 - u * 0.4);

                // Bow continues plunging nose-down and pulls forward slightly
                bowGroup.position.set(u * 2.2, -u * 2.4, 0);
                bowGroup.rotation.set(0, 0, -u * 0.14);

                // Stern settles back briefly toward level as the keel snaps
                sternGroup.position.set(-u * 2.0, u * 1.6, 0);
                sternGroup.rotation.set(0, 0, u * 0.42);
            } else if (p < 1.0) {
                phaseEl.textContent = 'Final Plunge';
                const u = (p - 0.72) / 0.28;
                const plungeCurve = Math.pow(u, 1.45);
                targetY = -10.5;
                pitchZ = -0.34;
                listX = 0.05 * (1 - u);

                // Bow plunges deep ahead
                bowGroup.position.set(2.2 + u * 5.0, -2.4 - plungeCurve * 20.0, 0);
                bowGroup.rotation.set(0, 0, -0.14 - u * 0.28);

                // Stern rises up high into the air first, then plunges down beneath the waves
                const sternRise = u < 0.42
                    ? Math.sin((u / 0.42) * Math.PI * 0.5) * 9.5
                    : 9.5 - Math.pow((u - 0.42) / 0.58, 1.35) * 33.5;
                const sternTilt = u < 0.42
                    ? 0.42 + (u / 0.42) * 0.78
                    : 1.20 + ((u - 0.42) / 0.58) * 0.35;
                sternGroup.position.set(-2.0 - u * 3.5, 1.6 + sternRise, 0);
                sternGroup.rotation.set(0, 0, sternTilt);
            } else {
                phaseEl.textContent = 'Ship Lost — Reset to Float Again';
                targetY = -10.5;
                pitchZ = -0.34;
                listX = 0;
                bowGroup.position.set(7.2, -22.4, 0);
                bowGroup.rotation.set(0, 0, -0.42);
                sternGroup.position.set(-5.5, -22.4, 0);
                sternGroup.rotation.set(0, 0, 1.55);
                state.isSinking = false;
                state.hasSunk = true;
            }

            titanicGroup.position.y = targetY;
            titanicGroup.rotation.z = pitchZ;
            titanicGroup.rotation.x = listX + impactShake;

            // Flicker and dim deck/window lights as power fails
            const baseGlow = state.skyMode === 'night' ? 1.55 : (state.skyMode === 'sunset' ? 0.95 : 0.35);
            let glowFactor = 1.0;
            if (p >= 0.45 && p < 0.62) {
                glowFactor = 0.5 + 0.5 * Math.sin(waveTime * 28);
            } else if (p >= 0.62) {
                glowFactor = Math.max(0, 1 - (p - 0.62) / 0.14);
            }
            windowMaterials.forEach(mat => {
                mat.emissiveIntensity = baseGlow * glowFactor;
            });

            // Collapse each funnel only when the ocean water actually reaches its base
            titanicGroup.updateMatrixWorld(true);
            const worldFunnelPos = new THREE.Vector3();
            funnels.forEach(f => {
                if (!f.isCollapsing) {
                    f.group.getWorldPosition(worldFunnelPos);
                    if (worldFunnelPos.y <= 0.4) {
                        f.isCollapsing = true;
                    }
                }
                if (f.isCollapsing) {
                    f.collapseProgress = Math.min(1, f.collapseProgress + delta * 0.48);
                    const ease = Math.pow(f.collapseProgress, 1.6);
                    f.group.rotation.z = f.baseRotZ - ease * 1.45;
                    f.group.rotation.x = ease * 0.38 * f.fallDirX;
                    f.group.position.y = f.basePos.y - ease * 1.8;
                }
            });

            // Launch lifeboats: lower straight down on ropes first, then release and row away
            lifeboats.forEach(lb => {
                if (!lb.shouldLaunch) return;
                if (p >= lb.launchStart) {
                    if (!lb.launchedToScene) {
                        const worldPos = new THREE.Vector3();
                        lb.mesh.getWorldPosition(worldPos);
                        lb.parentGroup.remove(lb.mesh);
                        scene.add(lb.mesh);
                        lb.mesh.position.copy(worldPos);
                        lb.mesh.rotation.set(0, 0, 0);
                        lb.launchOrigin = worldPos.clone();
                        lb.launchedToScene = true;
                    }
                    const lp = Math.min(1, (p - lb.launchStart) / 0.55);
                    const waterY = Math.sin(waveTime * 1.1 + lb.phase) * 0.25 + 0.35;

                    if (lp < 0.38) {
                        // Phase 1: Lowering straight down beside the hull on ropes
                        const u = lp / 0.38;
                        const swayOut = lb.launchSide * 1.2 * Math.sin(Math.min(1, u * 3) * Math.PI * 0.5);
                        lb.mesh.position.x = lb.launchOrigin.x;
                        lb.mesh.position.z = lb.launchOrigin.z + swayOut;
                        lb.mesh.position.y = THREE.MathUtils.lerp(lb.launchOrigin.y, waterY, u);
                        lb.mesh.rotation.z = Math.sin(waveTime * 1.5 + lb.phase) * 0.03;
                        lb.mesh.rotation.x = 0;

                        // Stretch the two rope lines from the boat up to the davit anchor on deck
                        const davitWorld = lb.basePos.clone();
                        lb.parentGroup.localToWorld(davitWorld);
                        const rp = lb.ropes.geometry.attributes.position;
                        rp.setXYZ(0, lb.mesh.position.x - 0.95, lb.mesh.position.y + 0.3, lb.mesh.position.z);
                        rp.setXYZ(1, davitWorld.x - 0.95, davitWorld.y + 0.6, davitWorld.z + lb.launchSide * 0.5);
                        rp.setXYZ(2, lb.mesh.position.x + 0.95, lb.mesh.position.y + 0.3, lb.mesh.position.z);
                        rp.setXYZ(3, davitWorld.x + 0.95, davitWorld.y + 0.6, davitWorld.z + lb.launchSide * 0.5);
                        rp.needsUpdate = true;
                        lb.ropes.visible = true;
                    } else {
                        // Phase 2: Ropes released — boat drifts/rows away on the swells
                        if (lb.ropes) lb.ropes.visible = false;
                        const u = (lp - 0.38) / 0.62;
                        const ease = 1 - Math.pow(1 - u, 2);
                        lb.mesh.position.x = lb.launchOrigin.x + lb.driftX * ease;
                        lb.mesh.position.z = lb.launchOrigin.z + lb.launchSide * (1.2 + lb.driftDist * ease);
                        lb.mesh.position.y = waterY;
                        lb.mesh.rotation.z = Math.sin(waveTime * 1.3 + lb.phase) * 0.08;
                        lb.mesh.rotation.x = Math.cos(waveTime * 1.1 + lb.phase) * 0.06;
                    }
                }
            });

            // Animate rising foam/bubble spray around sinking bow & hull
            const bubbleIntensity = p < 0.95 ? Math.sin(p * Math.PI) : 0.15;
            bubbleParticles.forEach(b => {
                b.y += delta * b.speedY;
                if (b.y > 4.5) {
                    b.y = -3.5;
                    b.x = 12 + (Math.random() - 0.35) * 65 * (1 - p * 0.4);
                    b.z = (Math.random() - 0.5) * 18;
                }
                b.sprite.position.set(
                    b.x + Math.sin(waveTime + b.phase) * 0.6,
                    b.y,
                    b.z + Math.cos(waveTime + b.phase) * 0.6
                );
                b.sprite.scale.set(b.scale, b.scale, 1);
                b.sprite.material.opacity = bubbleIntensity * 0.65 * (1 - Math.abs(b.y) / 6);
            });
        }

        function updateHotspotPositions() {
            if (!state.showHotspots) return;
            const widthHalf = window.innerWidth / 2;
            const heightHalf = window.innerHeight / 2;

            titanicGroup.updateMatrixWorld();
            hotspotsData.forEach(spot => {
                const pin = document.getElementById(`hotspot-${spot.id}`);
                if (!pin) return;

                const worldPos = spot.pos.clone().applyMatrix4(titanicGroup.matrixWorld);
                worldPos.project(camera);

                if (worldPos.z > 1) {
                    pin.style.display = 'none';
                } else {
                    pin.style.display = 'flex';
                    pin.style.left = `${(worldPos.x * widthHalf) + widthHalf}px`;
                    pin.style.top = `${-(worldPos.y * heightHalf) + heightHalf}px`;
                }
            });
        }

        function onWindowResize() {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }

        function animate() {
            requestAnimationFrame(animate);
            const delta = Math.min(state.clock.getDelta(), 0.05);

            if (state.sailing) {
                waveTime += delta * 1.1;

                // 1. Animate Ocean Swells
                const posAttr = oceanGeo.attributes.position;
                for (let i = 0; i < posAttr.count; i++) {
                    const bx = oceanBaseVertices[i * 3];
                    const bz = oceanBaseVertices[i * 3 + 2];
                    const waveY =
                        Math.sin(bx * 0.06 + waveTime * 1.8) * 0.55 +
                        Math.cos(bz * 0.08 + waveTime * 1.3) * 0.35;
                    posAttr.setY(i, waveY);
                }
                posAttr.needsUpdate = true;
                oceanGeo.computeVertexNormals();

                // 2. Gentle Ship Pitching & Rolling (skipped when sinking/sunk)
                if (!state.isSinking && !state.hasSunk) {
                    titanicGroup.position.y = Math.sin(waveTime * 0.95) * 0.24;
                    titanicGroup.rotation.z = Math.sin(waveTime * 0.85) * 0.014;
                    titanicGroup.rotation.x = Math.cos(waveTime * 0.65) * 0.018;
                }

                // 3. Spin Triple Bronze Propellers
                const propSpeed = (state.isSinking || state.hasSunk) ? Math.max(0, 1 - state.sinkProgress * 2.2) : 1.0;
                propellers.forEach(p => {
                    p.mesh.rotation.x += delta * 11.0 * propSpeed * p.dir;
                });

                // 4. Animate Coal Smoke Plumes
                const smokeFade = (state.isSinking || state.hasSunk) ? Math.max(0, 1 - state.sinkProgress * 1.6) : 1.0;
                smokeParticles.forEach(p => {
                    p.age += delta * p.speed;
                    if (p.age > 1.0) p.age = 0;

                    const t = p.age;
                    p.sprite.position.x = p.origin.x - t * 28.0;
                    p.sprite.position.y = p.origin.y + Math.pow(t, 0.8) * 9.5;
                    p.sprite.position.z = p.origin.z + p.driftZ * t * 3.5 + Math.sin(waveTime + t * 5) * 0.35;

                    const scale = 2.2 + t * 7.5;
                    p.sprite.scale.set(scale, scale, 1);
                    p.sprite.material.opacity = Math.sin(t * Math.PI) * (state.isNight ? 0.35 : 0.58) * smokeFade;
                });
            }

            // Update Sinking Sequence
            if (state.isSinking || state.hasSunk) {
                updateSinkingSequence(delta);
            }

            // Smooth Camera Preset / Hotspot Transition
            if (state.isTransitioningCamera) {
                camera.position.lerp(state.cameraTargetPos, delta * 3.5);
                controls.target.lerp(state.controlsTargetPos, delta * 3.5);
                if (
                    camera.position.distanceTo(state.cameraTargetPos) < 0.25 &&
                    controls.target.distanceTo(state.controlsTargetPos) < 0.25
                ) {
                    state.isTransitioningCamera = false;
                }
            }

            controls.update();
            updateHotspotPositions();
            renderer.render(scene, camera);
        }

        window.onload = function () {
            init();
        };
        if (document.readyState === 'complete') {
            init();
        }
    </script>
</body>
</html>
