const { MongoClient}  = require("mongodb");

const uri = "mongodb://localhost:27017";
const client = new MongoClient(uri);

async function pushData() {
    try {
        await client.connect();
        const db = client.db("factory");
        const collection = db.collection("sensor_data");

        const vibration = (Math.random() * 1.5).toFixed(2);
        const temperature = (25 + Math.random() * 10).toFixed(2);
        const timestamp = new Date();

        const doc = {
            vibration: parseFloat(vibration),
            temperature: parseFloat(temperature),
            timestamp: timestamp,
        };

        await collection.insertOne(doc);
        console.log("Inserted:", doc);
    }   catch(err) {
        console.error("Error", err);
    }
}

setInterval(pushData, 5000);