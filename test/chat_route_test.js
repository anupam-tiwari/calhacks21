// Test script for the chat API route
const fetch = require('node-fetch');

const BASE_URL = 'http://localhost:3000'; // Adjust if your Next.js server runs on a different port

async function testChatRoute() {
  console.log('Testing chat API route...\n');
  
  const testCases = [
    {
      name: 'Simple greeting',
      messages: [
        { role: 'user', content: 'Hello, how are you?' }
      ]
    },
    {
      name: 'Multi-turn conversation',
      messages: [
        { role: 'user', content: 'What is 2+2?' },
        { role: 'assistant', content: '2+2 equals 4.' },
        { role: 'user', content: 'What about 3+3?' }
      ]
    },
    {
      name: 'Empty messages array (should fail)',
      messages: [],
      shouldFail: true
    }
  ];

  for (const testCase of testCases) {
    console.log(`\n🧪 Test Case: ${testCase.name}`);
    console.log(`Messages: ${JSON.stringify(testCase.messages, null, 2)}`);
    
    try {
      const response = await fetch(`${BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ messages: testCase.messages })
      });

      const responseText = await response.text();
      
      console.log(`Status: ${response.status}`);
      console.log(`Status Text: ${response.statusText}`);
      console.log(`Response Headers: ${JSON.stringify(Object.fromEntries(response.headers.entries()))}`);
      
      try {
        const data = JSON.parse(responseText);
        if (testCase.shouldFail && !response.ok) {
          console.log(`✅ Expected Failure: ${JSON.stringify(data, null, 2)}`);
        } else if (response.ok && !testCase.shouldFail) {
          console.log(`✅ Success: ${JSON.stringify(data, null, 2)}`);
        } else if (testCase.shouldFail) {
          console.log(`⚠️  Expected failure but got success: ${JSON.stringify(data, null, 2)}`);
        } else {
          console.log(`❌ Error Response: ${JSON.stringify(data, null, 2)}`);
        }
      } catch (parseError) {
        console.log(`❌ Failed to parse JSON response:`);
        console.log(`Raw Response (first 500 chars): ${responseText.substring(0, 500)}`);
      }
    } catch (error) {
      console.log(`❌ Request Failed: ${error.message}`);
      if (error.message.includes('ECONNREFUSED')) {
        console.log('   Make sure the Next.js dev server is running: npm run dev');
      }
    }
    
    console.log('\n' + '='.repeat(50));
  }
}

// Check if server is reachable
async function checkServer() {
  try {
    const response = await fetch(`${BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ messages: [] })
    });
    return true;
  } catch (error) {
    return false;
  }
}

// Run tests
(async () => {
  console.log('🔍 Checking if server is running...');
  const serverRunning = await checkServer();
  
  if (!serverRunning) {
    console.log('❌ Server is not running or not reachable');
    console.log('Please start the Next.js dev server:');
    console.log('  cd frontend/my-app && npm run dev');
    process.exit(1);
  }
  
  console.log('✅ Server is running!\n');
  await testChatRoute();
})();

