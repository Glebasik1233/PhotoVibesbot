from gradio_client import Client, handle_file

client = Client("multimodalart/cosxl")
try:
    result = client.predict(
        image=handle_file("https://upload.wikimedia.org/wikipedia/commons/b/b4/JPEG_example_down.jpg"),
        prompt="A beautiful cat",
        negative_prompt="",
        guidance_scale=7,
        steps=20,
        api_name="/run_edit"
    )
    print("Success:", result)
except Exception as e:
    import traceback
    traceback.print_exc()
