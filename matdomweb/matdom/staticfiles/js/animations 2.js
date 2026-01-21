// Matter.js module aliases
const { Engine, Render, Runner, Bodies, World, Events, Mouse, MouseConstraint, Body } = Matter;

// Create the engine and world
const engine = Engine.create();
const world = engine.world;
const container = document.querySelector('.animation-container');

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

// Array to hold all logo bodies
const logoBodies = [];

// Preload images and add them to Matter.js bodies when fully loaded
logos.forEach((logoPath) => {
    const img = new Image();
    img.src = logoPath;

    img.onload = () => {
        const logoBody = createLogoBody(logoPath);
        logoBodies.push(logoBody); // Add logo body to the array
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
            restitution: 0.9, // Bounciness off the floor
            friction: 0.001,  // Reduce sliding across the floor
            frictionAir: 0.01, // Reduce air friction to avoid slowdown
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

// Create a static floor that the logos will bounce on
const floor = Bodies.rectangle(container.clientWidth / 2, container.clientHeight - 10, container.clientWidth, 20, { 
    isStatic: true, 
    restitution: 1 // Make the floor bouncy
});
World.add(world, floor);

// Add the text as a static collision object (hidden body)
const textBody = Bodies.rectangle(
    container.clientWidth / 2, 
    container.clientHeight / 2, 
    1400, 100, // Dimensions of the text area (adjust these to match the size of your text)
    {
        isStatic: true, // Make the text body static
        render: {
            opacity: 0 // Keep the text body invisible, this just acts as a "hitbox" for the text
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
    Body.setPosition(floor, { x: container.clientWidth / 2, y: container.clientHeight - 10 });
    Body.setVertices(floor, [
        { x: 0, y: container.clientHeight - 10 },
        { x: container.clientWidth, y: container.clientHeight - 10 },
        { x: container.clientWidth, y: container.clientHeight },
        { x: 0, y: container.clientHeight }
    ]);
    Body.setPosition(textBody, { x: container.clientWidth / 2, y: container.clientHeight / 2 }); // Adjust text position on resize
    console.log('Resized canvas to:', render.canvas.width, render.canvas.height); // Debugging
});

// Handle collisions and off-screen logic
Events.on(engine, 'beforeUpdate', () => {
    logoBodies.forEach(body => {
        // Ensure the sprite cannot pass through the floor
        if (body.position.y > container.clientHeight - 30) {
            Body.setPosition(body, { x: body.position.x, y: container.clientHeight - 30 });
            Body.setVelocity(body, { x: body.velocity.x, y: -Math.abs(body.velocity.y) }); // Invert velocity to bounce up
        }

        // If a body moves off the left or right side of the screen, reset it to the top
        if (body.position.x < -50 || body.position.x > container.clientWidth + 50) {
            Body.setPosition(body, { x: Math.random() * container.clientWidth, y: -30 });
            Body.setVelocity(body, { x: 0, y: 0 }); // Reset velocity
            console.log('Repositioned sprite:', body); // Debugging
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
            // Invert velocity when the sprite collides with the text body
            const spriteBody = pair.bodyA === textBody ? pair.bodyB : pair.bodyA;
            spriteBody.velocity.y = -Math.abs(spriteBody.velocity.y); // Bounce upwards
            console.log("Logo collided with the text!");
        }
    });
});


