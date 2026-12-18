import * as VueRouter from 'vue-router';

import LoginPage from "../pages/LoginPage.vue";
import RegistrationPage from "../pages/RegistrationPage.vue";
import MainPage from "../pages/MainPage.vue";
import ToursPage from "../pages/ToursPage.vue";
import ProfilePage from "../pages/ProfilePage.vue";
import TourPage from "../pages/TourPage.vue";
import BookingsPage from "../pages/BookingsPage.vue";
import AiQuizPage from "../pages/AiQuizPage.vue";

const routes = [
    {   name: 'main',
        path: '/',
        component: MainPage
    },
    {   name: 'login',
        path: '/login',
        component: LoginPage
    },
    {   name:'registration',
        path: '/registration',
        component: RegistrationPage
    },
    {   name:'tours',
        path: '/tours',
        component: ToursPage
    },
    {   name:'tour',
        path: '/tour/:id',
        component: TourPage,
        props: true
    },
    {   name:'profile',
        path: '/profile',
        component: ProfilePage
    },
    {   name:'bookings',
        path: '/bookings',
        component: BookingsPage
    },
    {   name:'ai-quiz',
        path: '/ai-quiz',
        component: AiQuizPage
    },
]


const router = VueRouter.createRouter({history: VueRouter.createWebHistory(), routes,})

export default router