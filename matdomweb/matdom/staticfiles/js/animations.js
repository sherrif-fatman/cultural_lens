// test 3: precise hit-box using the inline text wrapper

console.log("JavaScript file loaded successfully!");

// Matter.js module aliases
const { Engine, Render, Runner, Bodies, World, Events, Mouse, MouseConstraint, Body } = Matter;

// Create engine and world
const engine    = Engine.create();
const world     = engine.world;
const container = document.querySelector('.animation-container');

// Set up the renderer
const render = Render.create({
  element: container,
  canvas:  document.getElementById('world'),
  engine:  engine,
  options: {
    width:       container.clientWidth,
    height:      container.clientHeight,
    wireframes:  false,
    background:  'transparent'
  }
});
Render.run(render);

// Create and start the runner
const runner = Runner.create();
Runner.run(runner, engine);

// Store logo bodies so we can reset on resize
const logoBodies = [];

// Scale logos based on viewport width
function getLogoScale() {
  const w = window.innerWidth;
  if (w <= 376)  return 0.5;
  if (w <= 1024) return 0.75;
  return 1;
}

// ——— NEW: create an invisible rectangle exactly matching the inline text width ———
function createTextBody() {
  const inner    = document.querySelector('.transition-text-inner');
  const cRect    = container.getBoundingClientRect();
  const tRect    = inner.getBoundingClientRect();

  const width    = tRect.width;
  const height   = tRect.height;
  const centerX  = tRect.left - cRect.left + width  / 2;
  const centerY  = tRect.top  - cRect.top  + height / 2;

  const body = Bodies.rectangle(centerX, centerY, width, height, {
    isStatic: true,
    render:   { opacity: 0 }
  });
  World.add(world, body);
  return body;
}

// Create the initial text hit-box
let textBody = createTextBody();

// Create a logo body with random x and fixed start y
function createLogoBody(path) {
  const scale = getLogoScale();
  const body  = Bodies.circle(
    Math.random() * container.clientWidth,
    -30,
    30 * scale,
    {
      restitution:    0.9,
      friction:       0.001,
      frictionAir:    0.01,
      angularDamping: 0.05,
      render: {
        sprite: {
          texture: path,
          xScale:  scale,
          yScale:  scale
        }
      }
    }
  );
  World.add(world, body);
  return body;
}

// Preload logo images and add to physics world
logos.forEach(path => {
  const img = new Image();
  img.src = path;
  img.onload  = () => logoBodies.push(createLogoBody(path));
  img.onerror = () => console.error(`Failed to load logo: ${path}`);
});

// Set up mouse dragging, but allow page scroll
const mouse = Mouse.create(render.canvas);
const mc    = MouseConstraint.create(engine, {
  mouse:      mouse,
  constraint: { stiffness: 0.2, render: { visible: false } }
});
World.add(world, mc);
mc.mouse.element.removeEventListener("wheel", mc.mouse.mousewheel);
mc.mouse.element.removeEventListener("DOMMouseScroll", mc.mouse.mousewheel);
render.canvas.addEventListener('wheel', () => {}, { passive: true });
container.style.overscrollBehavior     = 'auto';
render.canvas.style.overscrollBehavior = 'auto';

// ——— UPDATED: on resize, clear and rebuild hit-box + logos ———
function resizeElements() {
  World.clear(world, false, true);

  // rebuild text hit-box
  textBody = createTextBody();

  // rebuild logos
  logoBodies.length = 0;
  logos.forEach(path => logoBodies.push(createLogoBody(path)));

  // resize canvas to container
  render.canvas.width  = container.clientWidth;
  render.canvas.height = container.clientHeight;
}
let resizeTimeout;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimeout);
  resizeTimeout = setTimeout(resizeElements, 150);
});
resizeElements();  // initial sizing

// Physics loop: bounce off floor, wrap off-screen, scatter near mouse
Events.on(engine, 'beforeUpdate', () => {
  logoBodies.forEach(body => {
    // bounce on floor
    if (body.position.y > container.clientHeight - 50) {
      Body.setPosition(body, { x: body.position.x, y: container.clientHeight - 50 });
      Body.setVelocity(body, { x: body.velocity.x, y: -Math.abs(body.velocity.y) });
    }
    // reset off left/right
    if (body.position.x < -50 || body.position.x > container.clientWidth + 50) {
      Body.setPosition(body, { x: Math.random() * container.clientWidth, y: -50 });
      Body.setVelocity(body, { x: 0, y: 0 });
    }
    // scatter when close to mouse
    const dx = body.position.x - mouse.position.x;
    const dy = body.position.y - mouse.position.y;
    if (Math.hypot(dx, dy) < 100) {
      const angle = Math.atan2(dy, dx), force = 0.02;
      Body.applyForce(body, body.position, {
        x: Math.cos(angle) * force,
        y: Math.sin(angle) * force
      });
    }
  });
});

// Collision: bounce logos off the text hit-box
Events.on(engine, 'collisionStart', event => {
  event.pairs.forEach(pair => {
    if (pair.bodyA === textBody || pair.bodyB === textBody) {
      const logo = pair.bodyA === textBody ? pair.bodyB : pair.bodyA;
      logo.velocity.y = -Math.abs(logo.velocity.y);
    }
  });
});






