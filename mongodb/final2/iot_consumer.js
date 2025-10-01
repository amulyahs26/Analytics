const { EventHubConsumerClient } = require("@azure/event-hubs");
const { MongoClient } = require("mongodb")

const connectionString = "Endpoint=sb://iothub-ns-amulyaioth-67004761-96b72472a4.servicebus.windows.net/;SharedAccessKeyName=iothubowner;SharedAccessKey=G/yadtS6fhXbrAxrrHdPxW9pilzXoDoKCAIoTLnBeoU=;EntityPath=amulyaiothub";
eventHubName = "amulyaiothub"

const mongoClient = new MongoClient("mongodb://localhost:27017");
let collection;

async function main() {
    await mongoClient.connect();
    collection = mongoClient.db("factory").collection("sensor_data");

    const consumerClient = new EventHubConsumerClient(
        "$Default",
        connectionString,
        eventHubName
    );

    console.log("Listening for IoT Hub events...")

    await consumerClient.subscribe({
        processEvents: async (events,context ) => {
            for (const event of events) {
                try {
                    const data = event.body;
                    await collection.insertOne(data);
                    console.log("Stored in Mongodb:",data);
                }   catch(err) {
                    console.error("Error saving:", err);
                }
            }
        },
        processError: async (err, context) => {
            console.error("Error in eventHub consumer:", err);
        },
    });
}

main();