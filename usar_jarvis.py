import torch
from PIL import Image
import torchvision.transforms as transforms
from model1cnn import JarvisCNN   # importa a classe do outro arquivo

# Carregar modelo treinado
model = JarvisCNN()
model.load_state_dict(torch.load("jarvis_cnn.pth"))
model.eval()

# Transformação da imagem
transform = transforms.Compose([
    transforms.Resize((28,28)),
    transforms.ToTensor(),
    transforms.Normalize((0.5,), (0.5,))
])

# Testar com uma imagem própria
img = Image.open("meu_numero.png").convert("L")
img_tensor = transform(img).unsqueeze(0)

with torch.no_grad():
    output = model(img_tensor)
    _, predicted = torch.max(output.data, 1)
    print("Número reconhecido:", predicted.item())
