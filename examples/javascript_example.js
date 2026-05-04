const { LLMGatewayClient, chat } = require('../clients/javascript_client');

async function example1_basic() {
    console.log('='.repeat(60));
    console.log('Example 1: Basic Usage');
    console.log('='.repeat(60));

    const client = new LLMGatewayClient('http://localhost:8000');

    const response = await client.chat('What is LLM?');

    console.log(`\nPrompt: What is LLM?`);
    console.log(`Response: ${response.text.substring(0, 100)}...`);
    console.log(`Provider: ${response.provider}`);
    console.log(`Model: ${response.model}`);
    console.log(`Cost: $${response.cost}`);
    console.log(`Cached: ${response.cached}`);
}

async function example2_with_options() {
    console.log('\n' + '='.repeat(60));
    console.log('Example 2: With Options');
    console.log('='.repeat(60));

    const client = new LLMGatewayClient('http://localhost:8000');

    const response = await client.chat('Explain AI', {
        provider: 'openai',
        budget: 'cheap',
        userId: 'demo_user'
    });

    console.log(`\nPrompt: Explain AI`);
    console.log(`Response: ${response.text.substring(0, 100)}...`);
    console.log(`Provider: ${response.provider}`);
    console.log(`Cost: $${response.cost}`);
}

async function example3_cost_tracking() {
    console.log('\n' + '='.repeat(60));
    console.log('Example 3: Cost Tracking');
    console.log('='.repeat(60));

    const client = new LLMGatewayClient('http://localhost:8000');

    let totalCost = 0;
    const prompts = [
        'Hi',
        'What is AI?',
        'Explain cloud computing'
    ];

    for (const prompt of prompts) {
        const response = await client.chat(prompt, { userId: 'cost_demo' });
        totalCost += response.cost;
        console.log(`\nPrompt: ${prompt}`);
        console.log(`  Cost: $${response.cost}`);
    }

    console.log(`\nTotal cost: $${totalCost.toFixed(4)}`);

    const status = await client.getUserStatus('cost_demo');
    console.log(`\nUser status:`);
    console.log(`  Requests: ${status.cost.requests}`);
    console.log(`  Total spent: $${status.cost.total}`);
}

async function example4_convenience() {
    console.log('\n' + '='.repeat(60));
    console.log('Example 4: Convenience Function');
    console.log('='.repeat(60));

    const response = await chat('Hello!');

    console.log(`\nResponse: ${response}`);
    console.log(`Cost: $${response.cost}`);
}

async function runExamples() {
    console.log('\nLLM Gateway JavaScript Client Examples\n');
    console.log('Make sure the API is running on http://localhost:8000\n');

    try {
        await example1_basic();
        await example2_with_options();
        await example3_cost_tracking();
        await example4_convenience();

        console.log('\n' + '='.repeat(60));
        console.log('All examples completed!');
        console.log('='.repeat(60));

    } catch (error) {
        console.error('\nError:', error.message);
        console.log('\nMake sure:');
        console.log('1. API is running: uvicorn src.main:app --reload');
        console.log('2. You have valid API keys in .env');
    }
}

if (require.main === module) {
    runExamples();
}