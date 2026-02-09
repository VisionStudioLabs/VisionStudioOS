import express from 'express';
import cors from 'cors';
import helmet from 'helmet';

const app = express();
const PORT = process.env.PORT || 3001;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', timestamp: new Date().toISOString() });
});

app.get('/api/stats', (req, res) => {
  res.json({
    users: 12847,
    revenue: 2400000,
    uptime: 99.94
  });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
