# -*- coding: utf-8 -*-
"""
Universidad Nacional Abierta y a Distancia — UNAD
Escuela de Ciencias Básicas, Tecnología e Ingeniería — ECBTI
Curso: Programación — Código 213023
Fase 4 — Componente Práctico: Manejo de Excepciones
Ejercicio 1 — Anexo 3: Sistema Integral de Gestión de Clientes, Servicios y Reservas
Empresa: Software FJ

Estudiante: Kevin Alfonso Gómez Urbano
Grupo: 2204
Fecha: 05 de diciembre de 2026
"""

from abc import ABC, abstractmethod
import logging

# ====================== CONFIGURACIÓN DE LOGGING ======================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('registro.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ====================== EXCEPCIONES PERSONALIZADAS ======================

class DatoInvalidoError(Exception):
    """Se lanza cuando un dato no cumple con el formato o valor esperado"""
    pass

class ClienteDuplicadoError(Exception):
    """Se lanza cuando se intenta registrar un cliente que ya existe"""
    pass

class ReservaInvalidaError(Exception):
    """Se lanza cuando la reserva no cumple con las condiciones necesarias"""
    pass

class ServicioNoDisponibleError(Exception):
    """Se lanza cuando se intenta usar un servicio que no está disponible"""
    pass

class OperacionNoPermitidaError(Exception):
    """Se lanza cuando se intenta una operación no autorizada"""
    pass

# ====================== CLASE ABSTRACTA: ENTIDAD ======================

class Entidad(ABC):
    """Clase abstracta que representa una entidad general del sistema"""
    
    def __init__(self, identificador):
        self._identificador = identificador
    
    @property
    def identificador(self):
        return self._identificador
    
    @abstractmethod
    def validar_datos(self):
        """Valida que los datos de la entidad sean correctos"""
        pass
    
    @abstractmethod
    def __str__(self):
        """Representación textual de la entidad"""
        pass

# ====================== CLASE CLIENTE ======================

class Cliente(Entidad):
    """Clase que representa a un cliente con datos personales encapsulados"""
    
    def __init__(self, identificador, nombre, correo, telefono):
        super().__init__(identificador)
        self._nombre = nombre
        self._correo = correo
        self._telefono = telefono
        self._activo = True
    
    @property
    def nombre(self):
        return self._nombre
    
    @property
    def correo(self):
        return self._correo
    
    @property
    def telefono(self):
        return self._telefono
    
    @property
    def activo(self):
        return self._activo
    
    def validar_datos(self):
        """Valida que todos los datos del cliente sean correctos"""
        if not isinstance(self._identificador, (int, str)) or len(str(self._identificador).strip()) == 0:
            raise DatoInvalidoError("El identificador del cliente no puede estar vacío.")
        
        if len(self._nombre.strip()) < 2:
            raise DatoInvalidoError("El nombre debe tener al menos 2 caracteres.")
        
        if "@" not in self._correo or "." not in self._correo:
            raise DatoInvalidoError("El correo electrónico no tiene un formato válido.")
        
        if len(self._telefono) < 7 or not self._telefono.isdigit():
            raise DatoInvalidoError("El teléfono debe contener solo números y tener al menos 7 dígitos.")
        
        return True
    
    def desactivar(self):
        self._activo = False
    
    def __str__(self):
        estado = "Activo" if self._activo else "Inactivo"
        return f"Cliente(ID: {self._identificador}, Nombre: {self._nombre}, Correo: {self._correo}, Estado: {estado})"

# ====================== CLASE ABSTRACTA: SERVICIO ======================

class Servicio(ABC):
    """Clase abstracta que representa un servicio ofrecido por la empresa"""
    
    def __init__(self, codigo, nombre, costo_base, disponible=True):
        self._codigo = codigo
        self._nombre = nombre
        self._costo_base = costo_base
        self._disponible = disponible
    
    @property
    def codigo(self):
        return self._codigo
    
    @property
    def nombre(self):
        return self._nombre
    
    @property
    def disponible(self):
        return self._disponible
    
    def marcar_disponible(self):
        self._disponible = True
    
    def marcar_no_disponible(self):
        self._disponible = False
    
    @abstractmethod
    def calcular_costo(self, duracion, impuesto=0.0, descuento=0.0):
        """Calcula el costo final del servicio — método sobrecargado"""
        pass
    
    @abstractmethod
    def describir(self):
        """Retorna una descripción detallada del servicio"""
        pass
    
    def __str__(self):
        estado = "✅ Disponible" if self._disponible else "❌ No disponible"
        return f"Servicio: {self._nombre} ({self._codigo}) — Costo base: ${self._costo_base:,.2f} — {estado}"

# ---------------------- SERVICIOS ESPECIALIZADOS ----------------------

class ReservaSala(Servicio):
    """Servicio de reserva de salas de reuniones"""
    
    def __init__(self, codigo, nombre, costo_base, capacidad, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)
        self._capacidad = capacidad
    
    def calcular_costo(self, duracion, impuesto=0.0, descuento=0.0):
        """Costo = costo_base × horas × (1 + impuesto - descuento)"""
        if duracion <= 0:
            raise DatoInvalidoError("La duración debe ser mayor a cero horas.")
        subtotal = self._costo_base * duracion
        total = subtotal * (1 + impuesto) * (1 - descuento)
        return round(total, 2)
    
    def describir(self):
        return f"🏛️  {self._nombre} — Capacidad: {self._capacidad} personas — Tarifa por hora: ${self._costo_base:,.2f}"

class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos tecnológicos"""
    
    def __init__(self, codigo, nombre, costo_base, tipo_equipo, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)
        self._tipo_equipo = tipo_equipo
    
    def calcular_costo(self, duracion, impuesto=0.0, descuento=0.0):
        """Costo con descuento especial por días prolongados"""
        if duracion <= 0:
            raise DatoInvalidoError("La cantidad de días debe ser mayor a cero.")
        descuento_extra = 0.05 if duracion > 7 else 0.0
        subtotal = self._costo_base * duracion
        total = subtotal * (1 + impuesto) * (1 - descuento - descuento_extra)
        return round(total, 2)
    
    def describir(self):
        return f"💻 {self._nombre} — Tipo: {self._tipo_equipo} — Tarifa diaria: ${self._costo_base:,.2f}"

class AsesoriaEspecializada(Servicio):
    """Servicio de asesoría profesional especializada"""
    
    def __init__(self, codigo, nombre, costo_base, especialista, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)
        self._especialista = especialista
    
    def calcular_costo(self, duracion, impuesto=0.0, descuento=0.0):
        """Costo por hora con recargo por hora extra"""
        if duracion <= 0:
            raise DatoInvalidoError("Las horas de asesoría deben ser mayor a cero.")
        recargo = 1.15 if duracion > 2 else 1.0
        subtotal = self._costo_base * duracion * recargo
        total = subtotal * (1 + impuesto) * (1 - descuento)
        return round(total, 2)
    
    def describir(self):
        return f"🎓 {self._nombre} — Especialista: {self._especialista} — Tarifa por hora: ${self._costo_base:,.2f}"

# ====================== CLASE RESERVA ======================

class Reserva:
    """Clase que representa una reserva realizada por un cliente de un servicio"""
    
    ESTADOS = {"PENDIENTE", "CONFIRMADA", "CANCELADA", "COMPLETADA"}
    
    def __init__(self, numero_reserva, cliente, servicio, duracion):
        self._numero_reserva = numero_reserva
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = duracion
        self._estado = "PENDIENTE"
        self._costo_final = 0.0
    
    @property
    def numero(self):
        return self._numero_reserva
    
    @property
    def estado(self):
        return self._estado
    
    @property
    def cliente(self):
        return self._cliente
    
    @property
    def servicio(self):
        return self._servicio
    
    def confirmar(self):
        """Confirma la reserva si el servicio está disponible"""
        try:
            if not self._cliente.activo:
                raise OperacionNoPermitidaError("No se puede reservar: el cliente está inactivo.")
            
            if not self._servicio.disponible:
                raise ServicioNoDisponibleError(f"El servicio {self._servicio.nombre} no se encuentra disponible.")
            
            if self._duracion <= 0:
                raise DatoInvalidoError("La duración de la reserva debe ser mayor a cero.")
            
            self._costo_final = self._servicio.calcular_costo(self._duracion)
            self._estado = "CONFIRMADA"
            logger.info(f"✅ Reserva {self._numero_reserva} CONFIRMADA — Cliente: {self._cliente.nombre} — Servicio: {self._servicio.nombre} — Costo: ${self._costo_final:,.2f}")
            return True
        
        except (OperacionNoPermitidaError, ServicioNoDisponibleError, DatoInvalidoError) as e:
            logger.error(f"❌ Error al confirmar reserva {self._numero_reserva}: {e}")
            self._estado = "CANCELADA"
            raise ReservaInvalidaError(f"No se pudo confirmar la reserva: {e}") from e
    
    def cancelar(self, motivo="Sin motivo especificado"):
        """Cancela la reserva con un motivo registrado"""
        if self._estado == "COMPLETADA":
            logger.warning(f"⚠️  Intento de cancelar reserva ya completada: {self._numero_reserva}")
            raise OperacionNoPermitidaError("No se puede cancelar una reserva que ya ha sido completada.")
        
        self._estado = "CANCELADA"
        logger.info(f"🚫 Reserva {self._numero_reserva} CANCELADA — Motivo: {motivo}")
        return True
    
    def procesar(self):
        """Procesa y marca como completada la reserva"""
        if self._estado != "CONFIRMADA":
            raise OperacionNoPermitidaError("Solo se pueden procesar reservas confirmadas.")
        self._estado = "COMPLETADA"
        logger.info(f"✅ Reserva {self._numero_reserva} COMPLETADA — Costo final: ${self._costo_final:,.2f}")
        return self._costo_final
    
    def __str__(self):
        return (f"Reserva N°{self._numero_reserva} | Cliente: {self._cliente.nombre} | "
                f"Servicio: {self._servicio.nombre} | Duración: {self._duracion}h | "
                f"Estado: {self._estado} | Costo: ${self._costo_final:,.2f}")

# ====================== SISTEMA DE GESTIÓN ======================

class SistemaReservasFJ:
    """Sistema principal de gestión de clientes, servicios y reservas"""
    
    def __init__(self):
        self._clientes = {}
        self._servicios = {}
        self._reservas = []
        self._contador_reservas = 0
        logger.info("=== SISTEMA DE GESTIÓN DE RESERVAS — SOFTWARE FJ INICIADO ===")
    
    def registrar_cliente(self, cliente):
        """Registra un nuevo cliente con validación"""
        try:
            if not cliente.validar_datos():
                raise DatoInvalidoError("Los datos del cliente no son válidos.")
            
            if cliente.identificador in self._clientes:
                raise ClienteDuplicadoError(f"Ya existe un cliente con identificador: {cliente.identificador}")
            
            self._clientes[cliente.identificador] = cliente
            logger.info(f"✅ Cliente registrado: {cliente.nombre} (ID: {cliente.identificador})")
            return True
        
        except DatoInvalidoError as e:
            logger.error(f"❌ Error de validación al registrar cliente: {e}")
            raise
        except ClienteDuplicadoError as e:
            logger.error(f"❌ {e}")
            raise
        except Exception as e:
            logger.critical(f"🔥 Error inesperado al registrar cliente: {e}")
            raise
    
    def registrar_servicio(self, servicio):
        """Registra un nuevo servicio"""
        try:
            if servicio.codigo in self._servicios:
                raise DatoInvalidoError(f"Ya existe un servicio con código: {servicio.codigo}")
            
            self._servicios[servicio.codigo] = servicio
            logger.info(f"✅ Servicio registrado: {servicio.nombre} (Código: {servicio.codigo})")
            return True
        
        except DatoInvalidoError as e:
            logger.error(f"❌ {e}")
            raise
    
    def crear_reserva(self, id_cliente, codigo_servicio, duracion):
        """Crea una nueva reserva sin confirmar aún"""
        try:
            if id_cliente not in self._clientes:
                raise DatoInvalidoError(f"No existe cliente con ID: {id_cliente}")
            
            if codigo_servicio not in self._servicios:
                raise DatoInvalidoError(f"No existe servicio con código: {codigo_servicio}")
            
            if duracion <= 0:
                raise DatoInvalidoError("La duración debe ser mayor a cero.")
            
            cliente = self._clientes[id_cliente]
            servicio = self._servicios[codigo_servicio]
            
            self._contador_reservas += 1
            reserva = Reserva(self._contador_reservas, cliente, servicio, duracion)
            self._reservas.append(reserva)
            
            logger.info(f"📝 Reserva creada — N°{reserva.numero} — Cliente: {cliente.nombre} — Servicio: {servicio.nombre}")
            return reserva
        
        except DatoInvalidoError as e:
            logger.error(f"❌ Error al crear reserva: {e}")
            raise
    
    def listar_clientes(self):
        return list(self._clientes.values())
    
    def listar_servicios(self):
        return list(self._servicios.values())
    
    def listar_reservas(self):
        return self._reservas.copy()

# ====================== PROGRAMA PRINCIPAL Y PRUEBAS ======================

if __name__ == "__main__":
    print("=" * 60)
    print("   SISTEMA DE GESTIÓN DE RESERVAS — SOFTWARE FJ")
    print("   Ejercicio 1 — Anexo 3 — Fase 4 — UNAD")
    print("=" * 60)
    
    sistema = SistemaReservasFJ()
    
    # ========== PRUEBA 1: Registrar cliente válido ==========
    print("\n--- PRUEBA 1: Registrar cliente válido ---")
    try:
        cliente1 = Cliente(1001, "María López", "maria@correo.com", "3123456789")
        sistema.registrar_cliente(cliente1)
        print(f"✅ {cliente1}")
    except DatoInvalidoError as e:
        print(f"❌ Error: {e}")
    
    # ========== PRUEBA 2: Cliente con correo inválido ==========
    print("\n--- PRUEBA 2: Cliente con correo inválido ---")
    try:
        cliente2 = Cliente(1002, "Juan Pérez", "juancorreo.com", "3101234567")
        sistema.registrar_cliente(cliente2)
        print(f"✅ {cliente2}")
    except DatoInvalidoError as e:
        print(f"❌ Error detectado: {e}")
    
    # ========== PRUEBA 3: Cliente duplicado ==========
    print("\n--- PRUEBA 3: Registrar cliente duplicado ---")
    try:
        cliente_dup = Cliente(1001, "María López", "maria@correo.com", "3123456789")
        sistema.registrar_cliente(cliente_dup)
    except ClienteDuplicadoError as e:
        print(f"❌ Error detectado: {e}")
    
    # ========== PRUEBA 4: Registrar servicios ==========
    print("\n--- PRUEBA 4: Registrar servicios ---")
    try:
        sala = ReservaSala("S001", "Sala de Conferencias A", 50000, 30)
        equipo = AlquilerEquipo("E001", "Portátil HP", 15000, "Computadora Portátil")
        asesoria = AsesoriaEspecializada("A001", "Asesoría en Programación", 80000, "Ing. Carlos Ruiz")
        
        sistema.registrar_servicio(sala)
        sistema.registrar_servicio(equipo)
        sistema.registrar_servicio(asesoria)
        
        print(sala.describir())
        print(equipo.describir())
        print(asesoria.describir())
    except DatoInvalidoError as e:
        print(f"❌ Error: {e}")
    
    # ========== PRUEBA 5: Crear y confirmar reserva válida ==========
    print("\n--- PRUEBA 5: Crear y confirmar reserva válida ---")
    try:
        reserva1 = sistema.crear_reserva(1001, "S001", 3)
        print(f"📝 Reserva creada: {reserva1}")
        reserva1.confirmar()
        print(f"✅ {reserva1}")
    except ReservaInvalidaError as e:
        print(f"❌ Error: {e}")
    
    # ========== PRUEBA 6: Duración inválida ==========
    print("\n--- PRUEBA 6: Reserva con duración negativa ---")
    try:
        reserva2 = sistema.crear_reserva(1001, "S001", -2)
        reserva2.confirmar()
    except DatoInvalidoError as e:
        print(f"❌ Error detectado: {e}")
    
    # ========== PRUEBA 7: Cliente no existe ==========
    print("\n--- PRUEBA 7: Reserva con cliente inexistente ---")
    try:
        reserva3 = sistema.crear_reserva(9999, "S001", 2)
    except DatoInvalidoError as e:
        print(f"❌ Error detectado: {e}")
    
    # ========== PRUEBA 8: Servicio no existe ==========
    print("\n--- PRUEBA 8: Reserva con servicio inexistente ---")
    try:
        reserva4 = sistema.crear_reserva(1001, "XYZ999", 2)
    except DatoInvalidoError as e:
        print(f"❌ Error detectado: {e}")
    
    # ========== PRUEBA 9: Cancelar reserva ==========
    print("\n--- PRUEBA 9: Cancelar reserva ---")
    try:
        reserva1.cancelar("Cambio de horario por el cliente")
        print(f"🚫 Estado actual: {reserva1.estado}")
    except OperacionNoPermitidaError as e:
        print(f"❌ Error: {e}")
    
    # ========== PRUEBA 10: Procesar reserva cancelada ==========
    print("\n--- PRUEBA 10: Intentar procesar reserva cancelada ---")
    try:
        reserva1.procesar()
    except OperacionNoPermitidaError as e:
        print(f"❌ Error detectado: {e}")
    
    print("\n" + "=" * 60)
    print("✅ EJECUCIÓN FINALIZADA — Revisa el archivo registro.log")
    print("=" * 60)
