import docker
import os

IMAGE_NAME = "twin-sandbox"

def get_docker_client():
    try:
        return docker.from_env()
    except Exception as e:
        return None

def build_sandbox_image():
    """Builds the sandbox docker image if it doesn't exist."""
    client = get_docker_client()
    if not client:
        return "❌ Docker is not running. Please start Docker Desktop."
    
    print(f"🔨 Building {IMAGE_NAME} (this may take a minute)...")
    try:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "sandbox")
        client.images.build(path=path, tag=IMAGE_NAME)
        return f"✅ Image {IMAGE_NAME} built successfully."
    except Exception as e:
        return f"❌ Build failed: {e}"

def execute_in_sandbox(code: str):
    """Executes Python code in an ephemeral sandbox container that auto-deletes."""
    client = get_docker_client()
    if not client:
        return "❌ Docker is not running."

    # Ensure image exists
    try:
        client.images.get(IMAGE_NAME)
    except docker.errors.ImageNotFound:
        res = build_sandbox_image()
        if "❌" in res: 
            return res

    # Run code in one-off container (ephemeral - auto removed)
    try:
        output = client.containers.run(
            IMAGE_NAME,
            command=["python", "-c", code],
            mem_limit="512m",
            network_mode="none",  # No internet access for security
            remove=True,  # Auto-remove container after execution
            detach=False,  # Wait for completion
            stdout=True,
            stderr=True
        )
        
        result = output.decode("utf-8").strip()
        return result if result else "(No output)"

    except Exception as e:
        return f"❌ Execution error: {e}"
