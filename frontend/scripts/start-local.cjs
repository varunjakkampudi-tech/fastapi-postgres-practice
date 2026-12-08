/* Keep the practice development server local, not exposed to the network. */
process.env.HOST = "127.0.0.1";
process.env.PORT = "3000";
require("react-scripts/scripts/start");
