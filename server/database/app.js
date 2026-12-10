const express = require('express');
const mongoose = require('mongoose');
const Dealership = require('./dealership');
const Review = require('./review');
const { dealerships } = require('./data/dealerships.json');
const { reviews } = require('./data/reviews.json');

const app = express();
app.use(express.json({ limit: '32kb' }));
const handle = fn => (req, res, next) => Promise.resolve(fn(req, res)).catch(next);

app.get('/', (req, res) => res.json({ status: 'ready' }));
app.get('/fetchDealers/:state?', handle(async (req, res) => {
  const state = req.params.state;
  const filter = state && state !== 'All' ? { state } : {};
  res.json(await Dealership.find(filter).sort({ id: 1 }).select('-_id -__v').lean());
}));
app.get('/fetchDealer/:id', handle(async (req, res) => {
  res.json(await Dealership.find({ id: req.params.id }).select('-_id -__v').lean());
}));
app.get('/fetchReviews/dealer/:id', handle(async (req, res) => {
  res.json(await Review.find({ dealership: req.params.id }).sort({ id: -1 }).select('-_id -__v').lean());
}));
app.post('/insert_review', handle(async (req, res) => {
  const nextId = await mongoose.connection.collection('counters').findOneAndUpdate(
    { _id: 'review' }, { $inc: { value: 1 } }, { returnDocument: 'after' }
  );
  const { name, dealership, review, purchase, purchase_date, car_make, car_model, car_year, sentiment } = req.body;
  res.status(201).json(await Review.create({
    id: nextId.value, name, dealership, review, purchase, purchase_date, car_make, car_model, car_year, sentiment
  }));
}));
app.use((error, req, res, next) => {
  if (res.headersSent) return next(error);
  const invalid = error.name === 'ValidationError' || error.name === 'CastError' || error.status === 400;
  if (!invalid) console.error(error);
  res.status(invalid ? 400 : 500).json({ error: invalid ? 'Invalid request data' : 'Database request failed' });
});

async function start() {
  await mongoose.connect(process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/dealershipsDB');
  for (const [Model, data] of [[Dealership, dealerships], [Review, reviews]]) {
    await Model.init();
    await Model.bulkWrite(data.map(record => ({
      updateOne: { filter: { id: record.id }, update: { $setOnInsert: record }, upsert: true }
    })));
  }
  const latest = await Review.findOne().sort({ id: -1 }).lean();
  await mongoose.connection.collection('counters').updateOne(
    { _id: 'review' }, { $max: { value: latest.id } }, { upsert: true }
  );
  const port = process.env.PORT || 3030;
  app.listen(port, '0.0.0.0', () => console.log(`Dealership API listening on port ${port}`));
}

start().catch(error => {
  console.error(error);
  process.exit(1);
});
