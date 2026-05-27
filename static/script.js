let carrito = [];
let total = 0;

// AGREGAR AL CARRITO

function agregarCarrito(nombre, precio, id){

    fetch(`/comprar/${id}`)
    .then(response => response.json())
    .then(data => {

        if(data.error){

            alert("No hay stock disponible");
            return;
        }

        carrito.push({
            nombre:nombre,
            precio:parseFloat(precio),
            id:id
        });

        total += parseFloat(precio);

        actualizarCarrito();

    });

}

// ACTUALIZAR CARRITO

function actualizarCarrito(){

    let lista =
    document.getElementById("listaCarrito");

    lista.innerHTML = "";

    carrito.forEach((producto, index) => {

        lista.innerHTML += `
            <div class="item-carrito">

                <p>
                    ${producto.nombre}
                    - $${producto.precio}
                </p>

                <button onclick="eliminarProducto(${index})">
                    Eliminar
                </button>

            </div>
        `;
    });

    document.getElementById("total")
    .innerText = "$" + total.toFixed(2);
}

// ELIMINAR PRODUCTO

function eliminarProducto(index){

    let producto = carrito[index];

    fetch(`/devolver/${producto.id}`)
    .then(response => response.json())
    .then(data => {

        total -= parseFloat(producto.precio);

        carrito.splice(index, 1);

        actualizarCarrito();

    });

}

// MOSTRAR CARRITO

function mostrarCarrito(){

    document.getElementById("carrito")
    .style.right = "0";
}

// CERRAR CARRITO

function cerrarCarrito(){

    document.getElementById("carrito")
    .style.right = "-400px";
}

// FILTRAR PRODUCTOS

function filtrarProductos(categoria){

    let productos =
    document.querySelectorAll(".card");

    productos.forEach(producto => {

        if(categoria === "todos"){

            producto.style.display = "block";
        }

        else if(
            producto.dataset.categoria === categoria
        ){

            producto.style.display = "block";
        }

        else{

            producto.style.display = "none";
        }

    });

}

// PROCESAR COMPRA

function procesarCompra(){

    if(carrito.length === 0){
        alert("Tu carrito está vacío. ¡Añade algunos productos primero!");
        return;
    }

    alert("¡Muchas gracias por tu compra en Ferretería GAMES!\nTu pedido se ha procesado con éxito.");

    // Limpiamos el carrito ya que la compra fue realizada
    carrito = [];
    total = 0;

    // Actualizamos la pantalla y cerramos el menú del carrito
    actualizarCarrito();
    cerrarCarrito();

}