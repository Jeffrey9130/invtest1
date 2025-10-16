# Deployment Guide

## System Architecture

This is a full-stack inventory allocation system consisting of:
- **Backend**: FastAPI (Python) on port 8000
- **Frontend**: React + Vite (TypeScript) on port 5173

## Local Development

### Backend
```bash
cd inventory-backend
poetry install
poetry run fastapi dev src/app/main.py
```

Access at: http://localhost:8000
API Docs: http://localhost:8000/docs

### Frontend
```bash
cd inventory-frontend
npm install
npm run dev
```

Access at: http://localhost:5173

## Production Deployment

### Backend Deployment
The backend is deployed using the built-in deployment tool which deploys to Fly.io:

```bash
# From project root
deploy backend --dir=/home/ubuntu/inventory-allocation-system/inventory-backend
```

This will:
1. Package the FastAPI application
2. Deploy to Fly.io
3. Return a public URL (e.g., https://xxx.fly.dev)

### Frontend Deployment

After backend is deployed, update the frontend environment variable:

```bash
cd inventory-frontend
# Update .env file with production backend URL
echo "VITE_API_URL=https://your-backend-url.fly.dev" > .env.production
```

Build the frontend:
```bash
npm run build
```

Deploy the frontend:
```bash
# From project root
deploy frontend --dir=/home/ubuntu/inventory-allocation-system/inventory-frontend/dist
```

This will:
1. Upload the built static files
2. Deploy to a CDN
3. Return a public URL

## Post-Deployment Testing

1. Access the frontend URL
2. Login with admin credentials (admin@example.com / admin123)
3. Test all features:
   - Warehouse Health Monitor
   - Data Management (view tables)
   - Solve (run all three algorithms)
   - History (view results)

## Important Notes

1. **Data Persistence**: The backend uses in-memory storage. Data resets on restart.

2. **CORS Configuration**: The backend accepts requests from all origins (`allow_origins=["*"]`). This is suitable for development but should be restricted in production.

3. **Authentication**: Uses JWT tokens with SHA256 hashing. For production, consider using bcrypt.

4. **OR-Tools**: The MILP solver requires sufficient memory. Fly.io deployments should use at least 512MB RAM.

## Environment Variables

### Backend (.env)
- No environment variables required for basic deployment
- SECRET_KEY is hardcoded (should be externalized for production)

### Frontend (.env)
- `VITE_API_URL`: Backend API base URL
  - Development: http://localhost:8000
  - Production: Your deployed backend URL

## Troubleshooting

### Backend won't start
- Check Python version (requires 3.12+)
- Ensure all dependencies are installed via Poetry
- Check for port conflicts on 8000

### Frontend build fails
- Check Node version (requires 18+)
- Run `npm install` to ensure dependencies are installed
- Check for TypeScript errors

### CORS errors in browser
- Verify VITE_API_URL is set correctly
- Ensure backend CORS middleware is configured
- Check browser console for exact error

### Optimization solvers failing
- MILP solver requires memory - check Fly.io instance size
- Time limits may need adjustment for complex problems
- Check solver logs in backend console

## Monitoring

### Backend Health Check
```bash
curl https://your-backend-url.fly.dev/health-check
```

Should return: `{"status":"healthy"}`

### View Logs
```bash
deploy backend logs
```

## Scaling Considerations

For production use with multiple users:

1. **Database**: Replace in-memory storage with PostgreSQL
2. **Caching**: Add Redis for session management
3. **Authentication**: Implement proper OAuth2 or similar
4. **File Storage**: Use S3 or similar for uploaded Excel files
5. **Background Jobs**: Use Celery for long-running optimizations
6. **Load Balancing**: Add multiple backend instances behind a load balancer

## Security Checklist

- [ ] Replace hardcoded SECRET_KEY with environment variable
- [ ] Implement proper password hashing (bcrypt)
- [ ] Add rate limiting
- [ ] Restrict CORS origins to specific domains
- [ ] Add HTTPS enforcement
- [ ] Implement API key authentication for service-to-service calls
- [ ] Add input validation and sanitization
- [ ] Implement audit logging
- [ ] Regular security updates for dependencies

## Cost Estimation

Using Fly.io free tier:
- Backend: Free (with limits)
- Frontend: Free (with limits)

For production:
- Backend: ~$10-30/month (512MB-1GB RAM)
- Frontend: ~$5-10/month (CDN)
- Total: ~$15-40/month

## Support Contacts

For issues or questions:
- Backend: Check FastAPI logs and documentation
- Frontend: Check browser console and React DevTools
- OR-Tools: Refer to Google OR-Tools documentation
