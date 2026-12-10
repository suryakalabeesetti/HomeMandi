import { Routes, Route } from 'react-router-dom'

import ScrollToTop from './components/ScrollToTop.jsx'
import CustomerLayout from './layouts/CustomerLayout.jsx'
import RestaurantLayout from './layouts/RestaurantLayout.jsx'
import AdminLayout from './layouts/AdminLayout.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'

import Home from './pages/customer/Home.jsx'
import Restaurants from './pages/customer/Restaurants.jsx'
import RestaurantMenu from './pages/customer/RestaurantMenu.jsx'
import Cart from './pages/customer/Cart.jsx'
import Checkout from './pages/customer/Checkout.jsx'
import OrderConfirmation from './pages/customer/OrderConfirmation.jsx'
import Orders from './pages/customer/Orders.jsx'
import OrderDetail from './pages/customer/OrderDetail.jsx'
import Profile from './pages/customer/Profile.jsx'
import Addresses from './pages/customer/Addresses.jsx'
import Returns from './pages/customer/Returns.jsx'
import Login from './pages/customer/Login.jsx'
import Register from './pages/customer/Register.jsx'
import Offers from './pages/customer/Offers.jsx'
import About from './pages/customer/About.jsx'
import Contact from './pages/customer/Contact.jsx'
import NotFound from './pages/customer/NotFound.jsx'

import RestaurantLogin from './pages/restaurant/Login.jsx'
import RestaurantRegister from './pages/restaurant/Register.jsx'
import RestaurantApplicationStatus from './pages/restaurant/ApplicationStatus.jsx'
import RestaurantDashboard from './pages/restaurant/Dashboard.jsx'
import RestaurantOrders from './pages/restaurant/Orders.jsx'
import RestaurantMenuManage from './pages/restaurant/Menu.jsx'
import RestaurantOffers from './pages/restaurant/Offers.jsx'
import RestaurantReviews from './pages/restaurant/Reviews.jsx'
import RestaurantEarnings from './pages/restaurant/Earnings.jsx'
import RestaurantReturns from './pages/restaurant/Returns.jsx'
import RestaurantProfile from './pages/restaurant/Profile.jsx'

import AdminLogin from './pages/admin/Login.jsx'
import AdminDashboard from './pages/admin/Dashboard.jsx'
import AdminRestaurants from './pages/admin/Restaurants.jsx'
import AdminCustomers from './pages/admin/Customers.jsx'
import AdminOrders from './pages/admin/Orders.jsx'
import AdminPayments from './pages/admin/Payments.jsx'
import AdminReturns from './pages/admin/Returns.jsx'
import AdminCoupons from './pages/admin/Coupons.jsx'
import AdminSettings from './pages/admin/Settings.jsx'
import AdminSupport from './pages/admin/Support.jsx'
import AdminAuditLog from './pages/admin/AuditLog.jsx'

export default function App() {
  return (
    <>
      <ScrollToTop />
      <Routes>
        <Route element={<CustomerLayout />}>
          <Route path="/" element={<Home />} />
          <Route path="/restaurants" element={<Restaurants />} />
          <Route path="/restaurants/:id" element={<RestaurantMenu />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<ProtectedRoute role="customer"><Checkout /></ProtectedRoute>} />
          <Route path="/order-confirmation/:id" element={<ProtectedRoute role="customer"><OrderConfirmation /></ProtectedRoute>} />
          <Route path="/orders" element={<ProtectedRoute role="customer"><Orders /></ProtectedRoute>} />
          <Route path="/orders/:id" element={<ProtectedRoute role="customer"><OrderDetail /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute role="customer"><Profile /></ProtectedRoute>} />
          <Route path="/addresses" element={<ProtectedRoute role="customer"><Addresses /></ProtectedRoute>} />
          <Route path="/returns" element={<ProtectedRoute role="customer"><Returns /></ProtectedRoute>} />
          <Route path="/offers" element={<Offers />} />
          <Route path="/about" element={<About />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="*" element={<NotFound />} />
        </Route>

        <Route path="/restaurant/login" element={<RestaurantLogin />} />
        <Route path="/restaurant/register" element={<RestaurantRegister />} />
        <Route path="/restaurant/application-status" element={<ProtectedRoute role="restaurant_owner" loginPath="/restaurant/login"><RestaurantApplicationStatus /></ProtectedRoute>} />
        <Route element={<ProtectedRoute role="restaurant_owner" loginPath="/restaurant/login"><RestaurantLayout /></ProtectedRoute>}>
          <Route path="/restaurant/dashboard" element={<RestaurantDashboard />} />
          <Route path="/restaurant/orders" element={<RestaurantOrders />} />
          <Route path="/restaurant/menu" element={<RestaurantMenuManage />} />
          <Route path="/restaurant/offers" element={<RestaurantOffers />} />
          <Route path="/restaurant/reviews" element={<RestaurantReviews />} />
          <Route path="/restaurant/earnings" element={<RestaurantEarnings />} />
          <Route path="/restaurant/returns" element={<RestaurantReturns />} />
          <Route path="/restaurant/profile" element={<RestaurantProfile />} />
        </Route>

        <Route path="/admin/login" element={<AdminLogin />} />
        <Route element={<ProtectedRoute role="admin" loginPath="/admin/login"><AdminLayout /></ProtectedRoute>}>
          <Route path="/admin/dashboard" element={<AdminDashboard />} />
          <Route path="/admin/restaurants" element={<AdminRestaurants />} />
          <Route path="/admin/customers" element={<AdminCustomers />} />
          <Route path="/admin/orders" element={<AdminOrders />} />
          <Route path="/admin/payments" element={<AdminPayments />} />
          <Route path="/admin/returns" element={<AdminReturns />} />
          <Route path="/admin/coupons" element={<AdminCoupons />} />
          <Route path="/admin/support" element={<AdminSupport />} />
          <Route path="/admin/audit-log" element={<AdminAuditLog />} />
          <Route path="/admin/settings" element={<AdminSettings />} />
        </Route>
      </Routes>
    </>
  )
}
