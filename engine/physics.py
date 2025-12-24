# WHY ON EARTH WE WRITING WITH ; BROSEIDON?
# BECAUSE ITS HOW ITS DONE OUT HERE BOOOYAAA

import glm
from math import cos, sin
from .actor import *



physics_objects = []

def phys_add(obj):
    if obj not in physics_objects:
        physics_objects.append(obj)

def phys_remove(obj):
    if obj in physics_objects:
        physics_objects.remove(obj)

def get_phys_objects():
    return physics_objects



class aabb3d_t:
    def __init__(self, pos=glm.vec3(0), size=glm.vec3(0)):
        self.size = glm.vec3(size)
        self.from_pos_size(glm.vec3(pos), glm.vec3(size))

    def from_pos_size(self, pos, size):
        half = size * 0.5
        self.min = pos - half
        self.max = pos + half
        self.size = size
        return self

    def intersects(self, other):
        if self.max.x <= other.min.x or self.min.x >= other.max.x: return False
        if self.max.y <= other.min.y or self.min.y >= other.max.y: return False
        if self.max.z <= other.min.z or self.min.z >= other.max.z: return False
        return True

    def resolve(self, other, delta):
        dx1 = other.max.x - self.min.x
        dx2 = self.max.x - other.min.x
        dy1 = other.max.y - self.min.y
        dy2 = self.max.y - other.min.y
        dz1 = other.max.z - self.min.z
        dz2 = self.max.z - other.min.z

        if delta.y < 0:
            return glm.vec3(0, dy1 if dy1 < dy2 else -dy2, 0)

        pen = min(dx1, dx2, dy1, dy2, dz1, dz2)
        mtv = glm.vec3(0)

        if pen == dx1: mtv.x = dx1
        elif pen == dx2: mtv.x = -dx2
        elif pen == dy1: mtv.y = dy1
        elif pen == dy2: mtv.y = -dy2
        elif pen == dz1: mtv.z = dz1
        else: mtv.z = -dz2

        return mtv


class body3d_t(actor3d_t):
    def __init__(self, pos=glm.vec3(0), size=glm.vec3(1)):
        super().__init__()

        self.pos  = glm.vec3(pos)
        self.size = glm.vec3(size)

        self.aabb = aabb3d_t(self.pos, self.size)
        phys_add(self.aabb)  # ✅ REGISTER COLLIDER

        # Movement / physics
        self.velocity   = glm.vec3(0)
        self.on_ground  = False
        self.jump_down  = False
        self.sprinting  = False

        self.walk_speed   = 8.0
        self.sprint_speed = 11.0
        self.accel        = 6.9
        self.friction     = 10.0

        self.jump_impulse              = 7.5
        self.jump_impulse_sprint       = 9.5
        self.jump_forward_boost_sprint = 2.5

        self.gravity_up   = 18.0
        self.gravity_down = 26.0
        self.max_fall     = 35.0

        self.apex_vy         = 0.9
        self.apex_grav_scale = 0.55



    def get_flat_front(self):
        rot = self.get_global_rot()
        yaw = glm.radians(rot.y)
        v = glm.vec3(cos(yaw), 0, sin(yaw))
        return glm.normalize(v) if glm.length(v) > 0 else glm.vec3(0)

    def get_flat_right(self):
        r = glm.cross(self.get_flat_front(), glm.vec3(0, 1, 0))
        return glm.normalize(r) if glm.length(r) > 0 else glm.vec3(0)




    def probe_ground(self):
        self.on_ground = False
        probe = glm.vec3(0, -0.03, 0)

        pmin = self.aabb.min + probe
        pmax = self.aabb.max + probe

        for s in physics_objects:
            if s is self.aabb:
                continue

            if not (
                pmax.x <= s.min.x or pmin.x >= s.max.x or
                pmax.y <= s.min.y or pmin.y >= s.max.y or
                pmax.z <= s.min.z or pmin.z >= s.max.z
            ):
                self.on_ground = True
                return




    def move_fps(self, dtime, wishdir, jump_pressed, sprint_pressed):

        self.aabb.from_pos_size(self.get_global_pos(), self.size)

        wishdir = glm.vec3(wishdir)
        wishlen = glm.length(glm.vec3(wishdir.x, 0, wishdir.z))
        wishdir = glm.normalize(glm.vec3(wishdir.x, 0, wishdir.z)) if wishlen > 0 else glm.vec3(0)

        self.probe_ground()


        if jump_pressed and not self.jump_down and self.on_ground:
            self.velocity.y = self.jump_impulse_sprint if sprint_pressed else self.jump_impulse

            if sprint_pressed and wishlen > 0:
                boost = wishdir * self.jump_forward_boost_sprint
                self.velocity.x += boost.x
                self.velocity.z += boost.z

            self.on_ground = False

        self.jump_down = jump_pressed

        self.sprinting = sprint_pressed and self.on_ground
        speed = self.sprint_speed if self.sprinting else self.walk_speed

        wishvel = (
            self.get_flat_right() * wishdir.x +
            self.get_flat_front() * wishdir.z
        )

        if glm.length(wishvel) > 0:
            wishvel = glm.normalize(wishvel) * speed

        t = min(self.accel * dtime, 1.0)
        self.velocity.x += (wishvel.x - self.velocity.x) * t
        self.velocity.z += (wishvel.z - self.velocity.z) * t

        if wishlen == 0 and self.on_ground:
            f = min(self.friction * dtime, 1.0)
            self.velocity.x *= (1.0 - f)
            self.velocity.z *= (1.0 - f)

        g = self.gravity_up if self.velocity.y > 0 else self.gravity_down
        if 0 < self.velocity.y < self.apex_vy:
            g *= self.apex_grav_scale

        if not self.on_ground or self.velocity.y > 0:
            self.velocity.y -= g * dtime
            self.velocity.y = max(self.velocity.y, -self.max_fall)
        else:
            self.velocity.y = 0

        self.apply_movement(self.velocity * dtime)



    def apply_movement(self, delta):
        self._move_axis(glm.vec3(delta.x, 0, delta.z))
        self._move_axis(glm.vec3(0, delta.y, 0))

        self.pos = (self.aabb.min + self.aabb.max) * 0.5

        self.probe_ground()
        if self.on_ground and self.velocity.y < 0:
            self.velocity.y = 0

    def _move_axis(self, delta):
        if delta == glm.vec3(0):
            return

        self.aabb.min += delta
        self.aabb.max += delta

        for s in physics_objects:
            if s is self.aabb:
                continue

            if self.aabb.intersects(s):
                mtv = self.aabb.resolve(s, delta)
                self.aabb.min += mtv
                self.aabb.max += mtv




    def get_size(self): return self.size
    def set_size(self, size): self.size = size
    def get_aabb(self): return self.aabb



def lerp(start, end, value):
    return start + (end - start) * value
