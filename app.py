import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="F1 Ultra Realistic 2026", layout="wide")

st.markdown("""
    <style>
    .stApp { background: #000; }
    header {visibility: hidden;}
    .main .block-container { padding: 0; }
    #countdown {
        position: absolute; top: 40%; left: 50%; transform: translate(-50%, -50%);
        font-size: 120px; color: #ff0000; font-family: 'Arial Black'; z-index: 100;
        text-shadow: 0 0 20px #fff;
    }
    </style>
    """, unsafe_allow_html=True)

game_code = """
<div id="countdown"></div>
<div id="game-container" style="width: 100%; height: 100vh; background: #87CEEB;"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
    const container = document.getElementById('game-container');
    const cdDiv = document.getElementById('countdown');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x87CEEB);
    scene.fog = new THREE.Fog(0x87CEEB, 40, 200);
    
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 2000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    container.appendChild(renderer.domElement);

    // --- ULTRA GERÇEKÇİ IŞIKLANDIRMA ---
    const sun = new THREE.DirectionalLight(0xffffff, 1.5);
    sun.position.set(50, 100, 50);
    sun.castShadow = true;
    scene.add(sun);
    scene.add(new THREE.AmbientLight(0xffffff, 0.4));

    // --- ULTRA F1 ARACI YAPICI ---
    function createF1Car(color, isPlayer = false) {
        const group = new THREE.Group();
        const mat = new THREE.MeshStandardMaterial({ color: color, roughness: 0.1, metalness: 0.8 });
        
        // Gövde (Daha kavisli)
        const body = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.4, 3), mat);
        body.position.y = 0.3;
        
        // Kokpit (Cam efekti)
        const cockpit = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 16), new THREE.MeshStandardMaterial({color: 0x111, transparent: true, opacity: 0.8}));
        cockpit.scale.set(1, 0.5, 1.5);
        cockpit.position.set(0, 0.5, -0.2);
        
        // Tekerlekler (Geniş taban)
        const wheelGeo = new THREE.CylinderGeometry(0.4, 0.4, 0.3, 32);
        const wheelMat = new THREE.MeshStandardMaterial({color: 0x111, roughness: 0.9});
        for(let i=0; i<4; i++) {
            const w = new THREE.Mesh(wheelGeo, wheelMat);
            w.rotation.z = Math.PI/2;
            w.position.set(i<2 ? 0.7 : -0.7, 0.3, i%2==0 ? 1 : -1);
            group.add(w);
        }

        // Spoiler (Arka kanat)
        const spoiler = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.1, 0.6), mat);
        spoiler.position.set(0, 0.7, 1.3);
        
        group.add(body, cockpit, spoiler);
        if(isPlayer) {
            const nitro = new THREE.Mesh(new THREE.ConeGeometry(0.2, 1, 8), new THREE.MeshBasicMaterial({color: 0xffaa00}));
            nitro.rotation.x = Math.PI/2; nitro.position.set(0, 0.3, 1.6); nitro.visible = false;
            group.add(nitro);
            group.userData.nitro = nitro;
        }
        return group;
    }

    const player = createF1Car(0xff0000, true);
    scene.add(player);

    // --- SONSUZ PİST SİSTEMİ ---
    const trackSegments = [];
    function createTrackSegment(zPos) {
        const seg = new THREE.Group();
        const road = new THREE.Mesh(new THREE.PlaneGeometry(16, 50), new THREE.MeshStandardMaterial({color: 0x222222}));
        road.rotation.x = -Math.PI / 2;
        
        // Yan şeritler
        const lineGeo = new THREE.PlaneGeometry(0.3, 50);
        const lineMat = new THREE.MeshBasicMaterial({color: 0xffffff});
        const l1 = new THREE.Mesh(lineGeo, lineMat); l1.position.set(-7.8, 0.01, 0); l1.rotation.x = -Math.PI/2;
        const l2 = new THREE.Mesh(lineGeo, lineMat); l2.position.set(7.8, 0.01, 0); l2.rotation.x = -Math.PI/2;
        
        seg.add(road, l1, l2);
        seg.position.z = zPos;
        // Viraj oluşturma (Rastgele kavis)
        seg.position.x = Math.sin(zPos * 0.01) * 15;
        scene.add(seg);
        return seg;
    }

    for(let i=0; i<20; i++) trackSegments.push(createTrackSegment(-i * 50));

    // --- RAKİPLER ---
    const rivals = [];
    const colors = [0xcccccc, 0x0055ff, 0xffcc00, 0x00ff22];
    for(let i=0; i<4; i++) {
        const r = createF1Car(colors[i]);
        r.userData.speed = 0.5 + Math.random() * 0.4;
        r.position.set((Math.random()-0.5)*10, 0, -50 - (i*40));
        scene.add(r);
        rivals.push(r);
    }

    // --- OYUN MANTIĞI ---
    let speed = 0, targetX = 0, gameState = "WAIT";
    let countdown = 3;

    const cdInterval = setInterval(() => {
        if(countdown > 0) { cdDiv.innerText = countdown; countdown--; }
        else { cdDiv.innerText = "GO!"; gameState = "RACE"; setTimeout(()=>cdDiv.innerText="", 1000); clearInterval(cdInterval); }
    }, 1000);

    document.addEventListener('keydown', e => {
        if(e.key === 'ArrowLeft') targetX = -6;
        if(e.key === 'ArrowRight') targetX = 6;
        if(e.code === 'Space' && gameState === "RACE") { speed = 2.8; player.userData.nitro.visible = true; }
    });
    document.addEventListener('keyup', e => {
        if(e.key === 'ArrowLeft' || e.key === 'ArrowRight') targetX = 0;
        if(e.code === 'Space') { speed = 1.2; player.userData.nitro.visible = false; }
    });

    function animate() {
        requestAnimationFrame(animate);
        if(gameState === "RACE") {
            player.position.z -= speed;
            
            // Sonsuz Yol Döngüsü
            trackSegments.forEach(seg => {
                if(seg.position.z > player.position.z + 50) seg.position.z -= 1000;
            });

            // Viraj Takibi ve Kamera
            const currentSegX = Math.sin(player.position.z * 0.01) * 15;
            player.position.x += (targetX + currentSegX - player.position.x) * 0.1;
            
            camera.position.set(player.position.x, 4, player.position.z + 8);
            camera.lookAt(player.position.x, 0, player.position.z - 20);

            // Rakip Hareketi
            rivals.forEach(r => {
                r.position.z -= r.userData.speed + (speed * 0.4);
                const rx = Math.sin(r.position.z * 0.01) * 15;
                r.position.x += (rx - r.position.x) * 0.05;
                if(r.position.z > player.position.z + 20) r.position.z -= 300; // Arkaya düşerse öne ışınla

                // Çarpışma
                if(Math.abs(r.position.z - player.position.z) < 2 && Math.abs(r.position.x - player.position.x) < 1.2) {
                    speed = 0.3; player.position.z += 1; // Sarsıntı
                }
            });
        }
        renderer.render(scene, camera);
    }
    animate();
</script>
"""

components.html(game_code, height=800)