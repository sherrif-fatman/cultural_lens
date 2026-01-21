// Matter.js module aliases
const { Engine, Render, Runner, Bodies, World, Events, Mouse, MouseConstraint, Body } = Matter;

// Create the engine and world
const engine = Engine.create();
const world = engine.world;
const container = document.querySelector('.hero-section .container');

// Setup renderer to use the canvas
const render = Render.create({
    element: container,
    canvas: document.getElementById('world'),
    engine: engine,
    options: {
        width: container.clientWidth,
        height: container.clientHeight,
        wireframes: false,
        background: 'transparent'
    }
});
Render.run(render);

// Create the runner
const runner = Runner.create();
Runner.run(runner, engine);

// Debugging: Log canvas and container dimensions
console.log('Canvas dimensions:', render.canvas.width, render.canvas.height);
console.log('Container dimensions:', container.clientWidth, container.clientHeight);

// Preload images and add them to Matter.js bodies when fully loaded
logos.forEach((logoPath) => {
    const img = new Image();
    img.src = logoPath;

    img.onload = () => {
        createLogoBody(logoPath); // Add each logo to the world
        console.log('Loaded logo:', logoPath); // Debugging: Log each loaded image
    };

    img.onerror = () => {
        console.error(`Failed to load image: ${logoPath}`);
    };
});

// Function to create a new logo body
function createLogoBody(logoPath) {
    const logoBody = Bodies.circle(
        Math.random() * container.clientWidth, 
        -30, // Start just above the screen
        30, 
        {
            restitution: 1, // Makes them bouncy
            render: {
                sprite: {
                    texture: logoPath,
                    xScale: 1, // Scale the logos
                    yScale: 1
                }
            }
        }
    );
    World.add(world, logoBody);
    return logoBody;
}

// Text collision object (still hidden)
const textBody = Bodies.rectangle(
    container.clientWidth / 2, 
    container.clientHeight / 2, 
    200, 50, 
    {
        isStatic: true,
        render: {
            opacity: 0 // Keep it invisible
        }
    }
);
World.add(world, textBody);

// Mouse interaction setup
const mouse = Mouse.create(render.canvas);
const mouseConstraint = MouseConstraint.create(engine, {
    mouse: mouse,
    constraint: {
        stiffness: 0.2,
        render: { visible: false }
    }
});
World.add(world, mouseConstraint);

// Handle window resize
window.addEventListener('resize', () => {
    render.canvas.width = container.clientWidth;
    render.canvas.height = container.clientHeight;
    console.log('Resized canvas to:', render.canvas.width, render.canvas.height); // Debugging
});

// Handle collisions and off-screen logic
Events.on(engine, 'beforeUpdate', () => {
    world.bodies.forEach(body => {
        // Skip static bodies (like textBody or walls)
        if (body.isStatic) return;

        // If a body moves below the screen, re-add it from the top
        if (body.position.y > container.clientHeight + 50) {
            Body.setPosition(body, { x: Math.random() * container.clientWidth, y: -30 });
            Body.setVelocity(body, { x: 0, y: 0 }); // Reset velocity
        }

        // Make logos scatter when the mouse comes near
        const distanceToMouse = Math.sqrt(
            (body.position.x - mouse.position.x) ** 2 + 
            (body.position.y - mouse.position.y) ** 2
        );

        if (distanceToMouse < 100) { // If mouse is within 100px, scatter
            const angle = Math.atan2(body.position.y - mouse.position.y, body.position.x - mouse.position.x);
            const force = 0.02;
            Body.applyForce(body, body.position, {
                x: Math.cos(angle) * force,
                y: Math.sin(angle) * force
            });
        }
    });
});

// Handle collisions with the text
Events.on(engine, 'collisionStart', event => {
    const pairs = event.pairs;
    pairs.forEach(pair => {
        if (pair.bodyA === textBody || pair.bodyB === textBody) {
            // Handle logo collision with the transition text
            console.log("Logo collided with the text!");
        }
    });
});

