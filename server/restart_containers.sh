#!/bin/bash

# Script to restart all containers with updated code

echo "Stopping all running containers..."
docker stop $(docker ps -q --filter "name=calhacks")

echo "Removing stopped containers..."
docker rm $(docker ps -aq --filter "name=calhacks")

echo "Pruning old images..."
docker image prune -f

echo "Done! Now spin up a new instance to get the updated code with CORS support."

