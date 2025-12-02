ollama list | tail -n +2 | awk '{print $1}' | xargs -I {} ollama pull {}
