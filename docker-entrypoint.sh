#!/bin/bash

# Add binary paths
export PATH="/root/.cargo/bin:/usr/local/bin:$PATH"

# Execute buildozer with the original arguments
exec buildozer "$@"