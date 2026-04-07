import matplotlib.pyplot as plt
import uuid
import os


def generate_graph(data, title="Analysis", graph_type="line"):

    os.makedirs("graphs", exist_ok=True)

    file_name = f"graph_{uuid.uuid4()}.png"

    file_path = os.path.join("graphs", file_name)

    x = data.get("x", [])
    y = data.get("y", [])

    plt.figure()

    if graph_type == "bar":
        plt.bar(x, y)

    elif graph_type == "pie":
        plt.pie(y, labels=x, autopct='%1.1f%%')

    elif graph_type == "scatter":
        plt.scatter(x, y)

    else:
        plt.plot(x, y, marker="o")

    plt.title(title)
    plt.tight_layout()

    plt.savefig(file_path)

    plt.close()

    return file_path